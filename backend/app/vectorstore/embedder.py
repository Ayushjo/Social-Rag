import asyncio
from functools import lru_cache

from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def _model() -> SentenceTransformer:
    return SentenceTransformer(MODEL_NAME)


async def embed_batch(chunks: list[dict], batch_size: int = 256, **_) -> list[dict]:
    texts = [c["content"] for c in chunks]

    loop = asyncio.get_event_loop()
    embeddings = await loop.run_in_executor(
        None,
        lambda: _model().encode(texts, batch_size=batch_size, show_progress_bar=False).tolist(),
    )
    for chunk, emb in zip(chunks, embeddings):
        chunk["embedding"] = emb
    return chunks


async def embed_query(text: str) -> list[float]:
    loop = asyncio.get_event_loop()
    emb = await loop.run_in_executor(
        None,
        lambda: _model().encode([text], show_progress_bar=False)[0].tolist(),
    )
    return emb
