import os

import chromadb

_client = chromadb.PersistentClient(path=os.getenv("CHROMA_PATH", "./chroma_db"))
_col = _client.get_or_create_collection(
    "social_content",
    metadata={"hnsw:space": "cosine"},
)


def filter_new(ids: list[str]) -> list[str]:
    if not ids:
        return []
    existing = set(_col.get(ids=ids, include=[])["ids"])
    return [i for i in ids if i not in existing]


def upsert(chunks: list[dict]) -> None:
    if not chunks:
        return
    _col.upsert(
        ids=[c["id"] for c in chunks],
        embeddings=[c["embedding"] for c in chunks],
        documents=[c["content"] for c in chunks],
        metadatas=[
            {k: v for k, v in c.items() if k not in ("id", "content", "embedding")}
            for c in chunks
        ],
    )


def query(embedding: list[float], n_results: int = 8) -> list[dict]:
    count = _col.count()
    if count == 0:
        return []
    res = _col.query(
        query_embeddings=[embedding],
        n_results=min(n_results, count),
        include=["documents", "metadatas", "distances"],
    )
    return [
        {"content": doc, "metadata": meta, "distance": dist}
        for doc, meta, dist in zip(
            res["documents"][0], res["metadatas"][0], res["distances"][0]
        )
    ]
