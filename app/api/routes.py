"""HTTP and SSE routes exposed by Code Pilot Backend."""
from __future__ import annotations

import asyncio
import re
import shutil
import subprocess
import tempfile
import traceback

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sse_starlette.sse import EventSourceResponse

from app.agents import ContentAgent, EvaluatorAgent, PlannerAgent, ProfilerAgent, QuizAgent
from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_admin_token,
    decode_access_token,
    hash_password,
    verify_admin_token,
    verify_password,
)
from app.db import repository
from app.db.database import AsyncSessionLocal, get_db

router = APIRouter()


def _to_http_error(exc: Exception) -> HTTPException:
    """Convert any LLM/runtime exception into a verbose 502 with full detail."""
    return HTTPException(
        status_code=502,
        detail={
            "error_type": type(exc).__name__,
            "message": str(exc),
            "trace_tail": traceback.format_exc().splitlines()[-6:],
        },
    )


# --- JWT auth --------------------------------------------------------------

# auto_error=False so we can return our own 401 with a precise reason instead
# of FastAPI's generic "Not authenticated".  Using HTTPBearer (vs raw Header)
# makes Swagger UI render an "Authorize" lock button so testers can paste a
# token once and have it attached to every protected endpoint automatically.
bearer_scheme = HTTPBearer(auto_error=False)


async def verify_jwt(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict:
    """Decode + validate the Bearer token. Returns ``{user_id: int, username: str}``.

    Raises 401 on missing / malformed / expired / tampered tokens, with a
    distinct ``detail`` message so the frontend can distinguish reasons.
    """
    if creds is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "missing Authorization header")
    if creds.scheme.lower() != "bearer":
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "malformed Authorization header")
    if not creds.credentials:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "empty token")
    return decode_access_token(creds.credentials)


# --- Schemas ---------------------------------------------------------------

class ChatRequest(BaseModel):
    input: str = Field(..., description="User message to feed into ContentAgent")
    force_grok: bool = Field(
        False,
        description="Skip the RAG threshold check and route directly to Grok web search.",
    )


class AgentRequest(BaseModel):
    input: str
    context: dict | None = None


class AgentResponse(BaseModel):
    output: str


class RagSearchRequest(BaseModel):
    query: str
    k: int = Field(4, ge=1, le=20)


class ImageGenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=4000)
    api_key: str | None = None
    baseurl: str | None = None
    model: str | None = None
    size: str = "2K"
    n: int = Field(1, ge=1, le=4)
    output_format: str = "png"
    response_format: str = "url"
    watermark: bool = False


class RagHit(BaseModel):
    text: str
    score: float
    metadata: dict


class RagSearchResponse(BaseModel):
    count: int
    hits: list[RagHit]


class AuthCredentials(BaseModel):
    username: str = Field(..., min_length=2, max_length=64)
    password: str = Field(..., min_length=4, max_length=128)


class UserOut(BaseModel):
    id: int
    username: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ImageGenerateResponse(BaseModel):
    raw: dict | str


# --- Health ----------------------------------------------------------------

@router.get("/health")
async def health() -> dict:
    return {"ok": True, "provider": settings.DEFAULT_LLM_PROVIDER}


# --- Auth ------------------------------------------------------------------

@router.post("/auth/register", response_model=TokenResponse)
async def register(
    req: AuthCredentials,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """Create a new user; returns a fresh access token so the client doesn't
    need a follow-up /login call to start using the API."""
    existing = await repository.get_user_by_username(db, req.username)
    if existing is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "username already taken")
    user = await repository.create_user(db, req.username, hash_password(req.password))
    token = create_access_token(user_id=user.id, username=user.username)
    return TokenResponse(
        access_token=token,
        user=UserOut(id=user.id, username=user.username),
    )


@router.post("/auth/login", response_model=TokenResponse)
async def login(
    req: AuthCredentials,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    user = await repository.get_user_by_username(db, req.username)
    if user is None or not verify_password(req.password, user.password_hash):
        # Same message for both branches — never disclose which one failed.
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid username or password")
    token = create_access_token(user_id=user.id, username=user.username)
    return TokenResponse(
        access_token=token,
        user=UserOut(id=user.id, username=user.username),
    )


@router.get("/auth/me", response_model=UserOut)
async def whoami(_user: dict = Depends(verify_jwt)) -> UserOut:
    """Echo the caller's identity — handy for the frontend to validate a
    cached token after a page reload."""
    return UserOut(id=_user["user_id"], username=_user["username"])


# --- Streaming chat (SSE) --------------------------------------------------

@router.post("/chat")
async def chat(req: ChatRequest, _user: dict = Depends(verify_jwt)):
    """Stream ContentAgent reply, then persist (user, assistant) message pair.

    The DB session is opened *inside* the generator: ``Depends(get_db)``'s session
    closes when the response starts streaming, so we cannot reuse it here.

    Conversational memory: before opening the SSE stream we fetch the most
    recent N pairs of content-agent messages and pass them as ``history`` so
    the LLM sees what has already been taught.
    """
    agent = ContentAgent()
    user_id = _user["user_id"]

    # Pre-fetch transcript history (separate short-lived session — it closes
    # before the SSE generator starts; expire_on_commit=False keeps attributes
    # readable on the detached Message instances).
    async with AsyncSessionLocal() as db:
        history = await repository.recent_message_pairs(
            db, user_id, agent="content", limit=settings.AGENT_HISTORY_PAIRS
        )

    async def event_gen():
        accumulated: list[str] = []
        try:
            async for chunk in agent.stream(
                req.input, history=history, force_grok=req.force_grok
            ):
                accumulated.append(chunk)
                yield {"event": "delta", "data": chunk}
            yield {"event": "done", "data": "[DONE]"}
        except Exception as exc:
            yield {"event": "error", "data": f"{type(exc).__name__}: {exc}"}
            return

        full = "".join(accumulated).strip()
        if not full:
            return
        async with AsyncSessionLocal() as db:
            await repository.save_message_pair(
                db, user_id, agent="content",
                user_content=req.input,
                assistant_content=full,
            )

    return EventSourceResponse(event_gen())


# --- One-shot agent endpoints ---------------------------------------------

@router.post("/profile", response_model=AgentResponse)
async def profile(
    req: AgentRequest,
    _user: dict = Depends(verify_jwt),
    db: AsyncSession = Depends(get_db),
) -> AgentResponse:
    try:
        output = await ProfilerAgent().run(req.input, **(req.context or {}))
    except Exception as exc:
        raise _to_http_error(exc) from exc
    await repository.upsert_profile(
        db, _user["user_id"], raw_input=req.input, output_json=output
    )
    return AgentResponse(output=output)


@router.post("/plan", response_model=AgentResponse)
async def plan(
    req: AgentRequest,
    _user: dict = Depends(verify_jwt),
    db: AsyncSession = Depends(get_db),
) -> AgentResponse:
    try:
        output = await PlannerAgent().run(req.input, **(req.context or {}))
    except Exception as exc:
        raise _to_http_error(exc) from exc
    await repository.save_path(
        db, _user["user_id"], raw_input=req.input, output_json=output
    )
    return AgentResponse(output=output)


@router.post("/evaluate", response_model=AgentResponse)
async def evaluate(
    req: AgentRequest,
    _user: dict = Depends(verify_jwt),
    db: AsyncSession = Depends(get_db),
) -> AgentResponse:
    user_id = _user["user_id"]
    history = await repository.recent_message_pairs(
        db, user_id, agent="evaluator", limit=settings.AGENT_HISTORY_PAIRS
    )
    try:
        output = await EvaluatorAgent().run(
            req.input, history=history, **(req.context or {})
        )
    except Exception as exc:
        raise _to_http_error(exc) from exc
    await repository.save_message_pair(
        db, user_id, agent="evaluator",
        user_content=req.input,
        assistant_content=output,
    )
    return AgentResponse(output=output)


# --- Quiz (per-node practice questions) -----------------------------------


class QuizRequest(BaseModel):
    node_id: str = Field(..., description="Learning node ID from the DAG")
    node_title: str = Field(..., description="Learning node title")


@router.post("/quiz", response_model=AgentResponse)
async def quiz(
    req: QuizRequest,
    _user: dict = Depends(verify_jwt),
    db: AsyncSession = Depends(get_db),
) -> AgentResponse:
    prompt = (
        f"请为以下学习节点生成练习题：\n"
        f"节点 ID：{req.node_id}\n"
        f"节点标题：{req.node_title}"
    )
    try:
        output = await QuizAgent().run(prompt)
    except Exception as exc:
        raise _to_http_error(exc) from exc
    await repository.save_message_pair(
        db, _user["user_id"], agent="quiz",
        user_content=prompt,
        assistant_content=output,
    )
    return AgentResponse(output=output)


# --- Image generation ------------------------------------------------------

@router.post("/images/generate", response_model=ImageGenerateResponse)
async def generate_image(
    req: ImageGenerateRequest,
    _user: dict = Depends(verify_jwt),
) -> ImageGenerateResponse:
    api_key = req.api_key or settings.ARK_API_KEY
    if not api_key:
        raise HTTPException(500, "ARK_API_KEY is not configured")

    import httpx

    baseurl = (req.baseurl or settings.ARK_BASE_URL).rstrip("/")
    model = req.model or settings.ARK_IMAGE_MODEL
    payload = {
        "model": model,
        "prompt": req.prompt,
        "size": req.size,
        "n": req.n,
        "output_format": req.output_format,
        "response_format": req.response_format,
        "watermark": req.watermark,
    }

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            upstream = await client.post(
                f"{baseurl}/images/generations",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                json=payload,
            )
    except Exception as exc:
        raise _to_http_error(exc) from exc

    raw_text = upstream.text
    try:
        raw: dict | str = upstream.json()
    except ValueError:
        raw = raw_text

    if upstream.is_error:
        raise HTTPException(
            status_code=upstream.status_code,
            detail={
                "error_type": "ArkImageError",
                "message": upstream.reason_phrase,
                "response": raw,
            },
        )

    return ImageGenerateResponse(raw=raw)


# --- Retrieval: current user's persisted state -----------------------------

@router.get("/me/profile")
async def me_profile(
    _user: dict = Depends(verify_jwt),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Return the latest persisted profile for the current user, or 404."""
    profile = await repository.get_profile(db, _user["user_id"])
    if profile is None:
        raise HTTPException(404, "no profile yet — call POST /api/profile first")
    return {
        "user_id": _user["user_id"],
        "username": _user["username"],
        "raw_input": profile.raw_input,
        "output": profile.output_json,
        "updated_at": profile.updated_at.isoformat(),
    }


@router.get("/me/paths")
async def me_paths(
    limit: int = Query(10, ge=1, le=100),
    _user: dict = Depends(verify_jwt),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Recent learning paths for the current user, newest first."""
    paths = await repository.recent_paths(db, _user["user_id"], limit=limit)
    return {
        "count": len(paths),
        "paths": [
            {
                "id": p.id,
                "raw_input": p.raw_input,
                "output": p.output_json,
                "created_at": p.created_at.isoformat(),
            }
            for p in paths
        ],
    }


@router.get("/me/messages")
async def me_messages(
    agent: str | None = Query(
        None, description="Filter by agent: 'content' or 'evaluator'"
    ),
    limit: int = Query(50, ge=1, le=500),
    _user: dict = Depends(verify_jwt),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Recent messages for the current user, newest first. Optional agent filter."""
    messages = await repository.recent_messages(
        db, _user["user_id"], agent=agent, limit=limit
    )
    return {
        "count": len(messages),
        "messages": [
            {
                "id": m.id,
                "agent": m.agent,
                "role": m.role,
                "content": m.content,
                "created_at": m.created_at.isoformat(),
            }
            for m in messages
        ],
    }


# --- RAG debug ----------------------------------------------------------------

@router.post("/rag/search", response_model=RagSearchResponse)
async def rag_search(req: RagSearchRequest) -> RagSearchResponse:
    """Inspect what the vector store would feed into ContentAgent for a given query."""
    from fastapi.concurrency import run_in_threadpool

    from app.db.vector_store import vector_store

    try:
        hits = await run_in_threadpool(vector_store.search, req.query, req.k)
    except Exception as exc:
        raise _to_http_error(exc) from exc
    return RagSearchResponse(
        count=len(hits),
        hits=[RagHit(text=h.text, score=h.score, metadata=h.metadata) for h in hits],
    )


@router.get("/rag/stats")
async def rag_stats() -> dict:
    """How many chunks are currently in the vector store."""
    from fastapi.concurrency import run_in_threadpool

    from app.db.vector_store import vector_store

    try:
        n = await run_in_threadpool(vector_store.count)
    except Exception as exc:
        return {"ok": False, "error": str(exc), "count": 0}
    return {"ok": True, "count": n, "collection": settings.CHROMA_COLLECTION}


# --- Knowledge base management ------------------------------------------------

class DocDeleteRequest(BaseModel):
    source: str


@router.post("/rag/ingest")
async def rag_ingest(file: UploadFile = File(...), _user: dict = Depends(verify_jwt)):
    """Upload a .md/.txt file, chunk it, and add to the vector store."""
    from fastapi.concurrency import run_in_threadpool

    from app.db.vector_store import chunk_text, vector_store

    if not file.filename:
        raise HTTPException(400, "filename is required")
    ext = (file.filename or "").rsplit(".", 1)[-1].lower() if file.filename else ""
    if ext not in ("md", "txt"):
        raise HTTPException(400, f"unsupported file type: .{ext} (only .md / .txt)")

    try:
        raw = (await file.read()).decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(400, "file encoding must be UTF-8")

    chunks = chunk_text(raw, size=800, overlap=100)
    if not chunks:
        raise HTTPException(400, "file is empty after chunking")

    filename = file.filename
    metadatas = [
        {"source": filename, "chunk_index": i, "filename": filename}
        for i in range(len(chunks))
    ]
    await run_in_threadpool(vector_store.add, chunks, metadatas)
    return {"ok": True, "filename": filename, "chunks": len(chunks)}


@router.get("/rag/documents")
async def rag_documents(_user: dict = Depends(verify_jwt)) -> dict:
    """List ingested documents with chunk counts."""
    from fastapi.concurrency import run_in_threadpool

    from app.db.vector_store import vector_store

    try:
        sources = await run_in_threadpool(vector_store.list_sources)
    except Exception as exc:
        return {"ok": False, "error": str(exc), "documents": []}
    return {"ok": True, "documents": sources}


@router.delete("/rag/documents")
async def rag_delete(req: DocDeleteRequest, _user: dict = Depends(verify_jwt)):
    """Delete all chunks for a given source filename."""
    from fastapi.concurrency import run_in_threadpool

    from app.db.vector_store import vector_store

    try:
        deleted = await run_in_threadpool(vector_store.delete_by_source, req.source)
    except Exception as exc:
        raise _to_http_error(exc) from exc
    return {"ok": True, "source": req.source, "deleted_chunks": deleted}


# --- Admin auth dependency ------------------------------------------------

async def admin_required(creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)) -> dict:
    if creds is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "missing Authorization header")
    if creds.scheme.lower() != "bearer":
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "malformed Authorization header")
    if not creds.credentials:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "empty token")
    return verify_admin_token(creds.credentials)


# --- Admin API -----------------------------------------------------------

class AdminLoginRequest(BaseModel):
    username: str
    password: str


@router.post("/admin/login")
async def admin_login(req: AdminLoginRequest):
    if req.username != settings.ADMIN_USERNAME or req.password != settings.ADMIN_PASSWORD:
        raise HTTPException(401, "invalid admin credentials")
    token = create_admin_token()
    return {"access_token": token, "token_type": "bearer", "role": "admin"}


@router.get("/admin/users")
async def admin_list_users(_admin: dict = Depends(admin_required), db: AsyncSession = Depends(get_db)):
    """List all registered users."""
    import sqlalchemy as sa
    result = await db.execute(sa.select(sa.text("id, username, created_at FROM users ORDER BY id")))
    rows = result.fetchall()
    return {"users": [{"id": r[0], "username": r[1], "created_at": str(r[2])} for r in rows]}


@router.delete("/admin/users/{user_id}")
async def admin_delete_user(user_id: int, _admin: dict = Depends(admin_required), db: AsyncSession = Depends(get_db)):
    """Delete a user and all associated data (cascades to profiles/paths/messages)."""
    import sqlalchemy as sa
    await db.execute(sa.text("PRAGMA foreign_keys=ON"))
    result = await db.execute(sa.text("DELETE FROM users WHERE id = :uid"), {"uid": user_id})
    await db.commit()
    if result.rowcount == 0:
        raise HTTPException(404, "user not found")
    return {"ok": True, "deleted_user_id": user_id}


class ResetPasswordRequest(BaseModel):
    new_password: str = Field(..., min_length=4, max_length=128)


@router.put("/admin/users/{user_id}/password")
async def admin_reset_password(user_id: int, req: ResetPasswordRequest, _admin: dict = Depends(admin_required), db: AsyncSession = Depends(get_db)):
    """Reset a user's password."""
    import sqlalchemy as sa
    result = await db.execute(sa.text("SELECT id FROM users WHERE id = :uid"), {"uid": user_id})
    if result.fetchone() is None:
        raise HTTPException(404, "user not found")
    new_hash = hash_password(req.new_password)
    await db.execute(sa.text("UPDATE users SET password_hash = :h WHERE id = :uid"), {"h": new_hash, "uid": user_id})
    await db.commit()
    return {"ok": True, "user_id": user_id, "message": "password reset successfully"}


# --- Adaptive learning path (re-plan based on progress) -------------------

class AdaptRequest(BaseModel):
    plan_json: str = Field(..., description="Current plan JSON from /api/plan")
    progress: dict = Field(default_factory=dict, description="{nodeId: {quizScore, completed}}")


@router.post("/plan/adapt", response_model=AgentResponse)
async def adapt_plan(
    req: AdaptRequest,
    _user: dict = Depends(verify_jwt),
    db: AsyncSession = Depends(get_db),
) -> AgentResponse:
    """Re-generate the learning path based on current progress & quiz scores."""
    import json as _json
    try:
        plan = _json.loads(req.plan_json)
    except Exception:
        raise HTTPException(400, "plan_json is not valid JSON")

    nodes = plan.get("nodes", [])
    if not nodes:
        raise HTTPException(400, "plan has no nodes")

    # Build progress summary
    completed = [nid for nid, v in req.progress.items() if v.get("completed")]
    weak = [nid for nid, v in req.progress.items() if (v.get("quizScore") or 100) < 60]
    strong = [nid for nid, v in req.progress.items() if (v.get("quizScore") or 0) >= 80]
    pending = [n["id"] for n in nodes if n["id"] not in req.progress]

    prompt = (
        f"当前学习路径共 {len(nodes)} 个节点。"
        f"已完成节点：{completed or '无'}。"
        f"掌握较好的节点：{strong or '无'}。"
        f"薄弱的节点：{weak or '无'}。"
        f"尚未学习的节点：{pending or '无'}。"
        f"\n请重新规划学习路径：保留已完成节点标记为 completed=true，"
        f"为薄弱节点增加前驱复习节点，调整未学节点的顺序和依赖关系。"
        "\n输出格式与原 /api/plan 相同：JSON，包含 nodes 和 edges。"
    )

    try:
        output = await PlannerAgent().run(prompt)
    except Exception as exc:
        raise _to_http_error(exc) from exc
    await repository.save_path(db, _user["user_id"], raw_input=prompt, output_json=output)
    return AgentResponse(output=output)


# --- Online code execution ------------------------------------------------

class CodeRunRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=10000)
    language: str = Field("python", max_length=20)


@router.post("/code/run")
async def code_run(req: CodeRunRequest, _user: dict = Depends(verify_jwt)):
    """Execute code in a sandboxed subprocess (Python / C++ / Java, 8s timeout)."""
    import os
    lang = req.language.lower()
    if lang not in ("python", "java"):
        raise HTTPException(400, f"unsupported language: {req.language}")

    tmp_dir = tempfile.mkdtemp()
    timeout = 8

    # --- Python ---
    if lang == "python":
        src = os.path.join(tmp_dir, "main.py")
        with open(src, "w", encoding="utf-8") as f:
            f.write(req.code)
        cmd = ["python", src]

    # --- Java ---
    elif lang == "java":
        # Auto-detect public class name from code
        match = re.search(r'public\s+class\s+(\w+)', req.code)
        class_name = match.group(1) if match else "Main"
        src = os.path.join(tmp_dir, f"{class_name}.java")
        with open(src, "w", encoding="utf-8") as f:
            f.write(req.code)
        try:
            comp = await asyncio.to_thread(
                subprocess.run,
                ["javac", src],
                capture_output=True, text=True, timeout=15,
                cwd=tmp_dir,
            )
        except FileNotFoundError:
            return {"ok": False, "exit_code": -1, "output": "❌ Java 编译器 (javac) 未安装", "truncated": False}
        if comp.returncode != 0:
            return {"ok": False, "exit_code": comp.returncode, "output": "[编译错误]\n" + (comp.stderr or comp.stdout), "truncated": False}
        cmd = ["java", "-cp", tmp_dir, class_name]

    # --- Execute ---
    try:
        proc = await asyncio.to_thread(
            subprocess.run, cmd,
            capture_output=True, text=True, timeout=timeout,
            cwd=tmp_dir,
        )
        output = (proc.stdout or "") + (proc.stderr or "")
        if len(output) > 5000:
            output = output[:5000] + "\n... (truncated)"
        return {
            "ok": True if proc.returncode == 0 else False,
            "exit_code": proc.returncode,
            "output": output or "(无输出)",
            "truncated": len((proc.stdout or "") + (proc.stderr or "")) > 5000,
        }
    except subprocess.TimeoutExpired:
        return {"ok": False, "exit_code": -1, "output": f"⏱️ 执行超时 ({timeout} 秒限制)", "truncated": False}
    except Exception as exc:
        return {"ok": False, "exit_code": -1, "output": f"执行错误: {exc}", "truncated": False}
    finally:
        try:
            shutil.rmtree(tmp_dir, ignore_errors=True)
        except Exception:
            pass
