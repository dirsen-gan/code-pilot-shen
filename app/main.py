"""Code Pilot Backend — FastAPI application entrypoint."""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.api.routes import router as api_router
from app.core.config import settings
from app.db.database import init_db

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    print(
        f"[startup] Code Pilot Backend ready · default LLM provider = "
        f"{settings.DEFAULT_LLM_PROVIDER} · db = {settings.DATABASE_URL}"
    )
    yield
    print("[shutdown] Code Pilot Backend stopped.")


app = FastAPI(
    title="Code Pilot Backend",
    version="0.1.0",
    description="Multi-agent learning copilot backend with pluggable LLM gateway.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.get("/", include_in_schema=False)
async def root():
    """Serve the demo HTML at the site root."""
    index = STATIC_DIR / "index.html"
    if index.exists():
        return FileResponse(index)
    return {"message": "Code Pilot Backend up. Visit /docs for Swagger UI."}


# --- PWA assets (must be served from root for service-worker scope) ---

@app.get("/manifest.json", include_in_schema=False)
async def pwa_manifest():
    return FileResponse(
        STATIC_DIR / "manifest.json",
        media_type="application/manifest+json; charset=utf-8",
    )


@app.get("/service-worker.js", include_in_schema=False)
async def pwa_service_worker():
    return FileResponse(
        STATIC_DIR / "service-worker.js",
        media_type="application/javascript; charset=utf-8",
        headers={"Service-Worker-Allowed": "/", "Cache-Control": "no-cache"},
    )


@app.get("/icon-{size}.png", include_in_schema=False)
async def pwa_icon(size: int):
    if size not in (192, 512):
        return {"error": "size must be 192 or 512"}
    return FileResponse(STATIC_DIR / f"icon-{size}.png", media_type="image/png")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
