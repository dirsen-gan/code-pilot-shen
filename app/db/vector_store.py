"""ChromaDB-backed vector store with DashScope embeddings (OpenAI-compatible)."""
from __future__ import annotations

import uuid
from dataclasses import dataclass
from pathlib import Path

from app.core.config import settings


@dataclass
class Hit:
    text: str
    score: float
    metadata: dict


class VectorStore:
    """Persistent ChromaDB collection with on-the-fly embedding via DashScope.

    Embeddings are computed by the OpenAI-compatible endpoint configured in
    ``OPENAI_BASE_URL`` + ``OPENAI_API_KEY`` (currently DashScope, model
    ``text-embedding-v3``). The store is lazy: nothing is initialized until
    the first ``add()`` or ``search()`` call.
    """

    # DashScope's embedding endpoint accepts up to 25 inputs per call.
    _EMBED_BATCH_SIZE = 10

    def __init__(self, persist_dir: str | None = None) -> None:
        self.persist_dir = persist_dir or settings.CHROMA_PERSIST_DIR
        self._client = None
        self._collection = None
        self._embed_client = None

    # ---------- lazy init ----------
    def _ensure_collection(self):
        if self._collection is not None:
            return
        import chromadb

        Path(self.persist_dir).mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(path=self.persist_dir)
        self._collection = self._client.get_or_create_collection(
            name=settings.CHROMA_COLLECTION,
            metadata={"hnsw:space": "cosine"},
        )

    def _ensure_embedder(self):
        if self._embed_client is not None:
            return
        api_key = settings.EMBEDDING_API_KEY or settings.OPENAI_API_KEY
        base_url = settings.EMBEDDING_BASE_URL or settings.OPENAI_BASE_URL
        if not api_key:
            raise RuntimeError(
                "EMBEDDING_API_KEY (or OPENAI_API_KEY) is required for RAG embeddings."
            )
        from openai import OpenAI

        kwargs: dict = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url
        self._embed_client = OpenAI(**kwargs)

    def _embed(self, texts: list[str]) -> list[list[float]]:
        self._ensure_embedder()
        out: list[list[float]] = []
        for i in range(0, len(texts), self._EMBED_BATCH_SIZE):
            batch = texts[i : i + self._EMBED_BATCH_SIZE]
            resp = self._embed_client.embeddings.create(
                model=settings.EMBEDDING_MODEL,
                input=batch,
                encoding_format="float",
            )
            out.extend(d.embedding for d in resp.data)
        return out

    # ---------- public API ----------
    def add(
        self,
        texts: list[str],
        metadatas: list[dict] | None = None,
        ids: list[str] | None = None,
    ) -> list[str]:
        if not texts:
            return []
        self._ensure_collection()
        ids = ids or [str(uuid.uuid4()) for _ in texts]
        if metadatas is None:
            metadatas = [{} for _ in texts]
        # Chroma rejects empty metadata dicts in some versions; use a placeholder.
        metadatas = [m or {"_": ""} for m in metadatas]
        embeddings = self._embed(texts)
        self._collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return ids

    def search(self, query: str, k: int = 5) -> list[Hit]:
        self._ensure_collection()
        if self._collection.count() == 0:
            return []
        qvec = self._embed([query])[0]
        resp = self._collection.query(
            query_embeddings=[qvec],
            n_results=k,
        )
        docs = (resp.get("documents") or [[]])[0]
        dists = (resp.get("distances") or [[0.0] * len(docs)])[0]
        metas = (resp.get("metadatas") or [[{}] * len(docs)])[0]
        # cosine distance ∈ [0, 2]; similarity ≈ 1 - distance, clamped to [0, 1]
        return [
            Hit(text=d, score=max(0.0, 1.0 - float(dist)), metadata=m or {})
            for d, dist, m in zip(docs, dists, metas)
        ]

    def count(self) -> int:
        self._ensure_collection()
        return self._collection.count()

    def reset(self) -> None:
        """Drop and recreate the collection — destructive."""
        self._ensure_collection()
        self._client.delete_collection(settings.CHROMA_COLLECTION)
        self._collection = None

    def list_sources(self) -> list[dict]:
        """Return unique document sources with chunk counts."""
        self._ensure_collection()
        if self._collection.count() == 0:
            return []
        result = self._collection.get(include=["metadatas"])
        metadatas = result.get("metadatas") or []
        source_map: dict[str, int] = {}
        for m in metadatas:
            src = (m or {}).get("source", "unknown")
            source_map[src] = source_map.get(src, 0) + 1
        return [{"source": k, "chunks": v} for k, v in sorted(source_map.items())]

    def delete_by_source(self, source: str) -> int:
        """Delete all chunks for a given source. Returns count deleted."""
        self._ensure_collection()
        before = self._collection.count()
        self._collection.delete(where={"source": source})
        after = self._collection.count()
        return before - after


def chunk_text(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    """Naive fixed-window chunker shared by ingest and API."""
    text = text.strip()
    if not text:
        return []
    if size <= overlap:
        raise ValueError("chunk size must be greater than overlap")
    chunks: list[str] = []
    step = size - overlap
    for start in range(0, len(text), step):
        piece = text[start : start + size].strip()
        if piece:
            chunks.append(piece)
        if start + size >= len(text):
            break
    return chunks


vector_store = VectorStore()
