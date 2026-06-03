import json
import os
from typing import AsyncIterator

from openai import AsyncOpenAI

from app.vectorstore import embedder, store

_llm = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL", "https://api.freemodel.dev"),
)
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

_SYSTEM = (
    "You are a helpful assistant. Answer the user's question using only the "
    "provided context from their social media posts. Cite sources inline as "
    "[1], [2], etc. Be concise and specific."
)


async def stream_answer(question: str) -> AsyncIterator[str]:
    try:
        q_emb = await embedder.embed_query(question)
        results = store.query(q_emb, n_results=8)
    except Exception as e:
        yield f"data: {json.dumps({'type': 'text', 'content': f'Error retrieving context: {e}'})}\n\n"
        yield "data: [DONE]\n\n"
        return

    if not results:
        yield f"data: {json.dumps({'type': 'text', 'content': 'No content ingested yet. Upload a file first.'})}\n\n"
        yield "data: [DONE]\n\n"
        return

    context = "\n\n".join(
        f"[{i + 1}] ({r['metadata'].get('platform', '')} {r['metadata'].get('date', '')})\n{r['content']}"
        for i, r in enumerate(results)
    )

    try:
        stream = await _llm.responses.create(
            model=LLM_MODEL,
            instructions=_SYSTEM,
            input=[{"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}],
            stream=True,
        )
        async for event in stream:
            if event.type == "response.output_text.delta" and event.delta:
                yield f"data: {json.dumps({'type': 'text', 'content': event.delta})}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'type': 'text', 'content': f'LLM error: {e}'})}\n\n"
        yield "data: [DONE]\n\n"
        return

    sources = [
        {"index": i + 1, **r["metadata"], "snippet": r["content"][:120]}
        for i, r in enumerate(results)
    ]
    yield f"data: {json.dumps({'type': 'sources', 'sources': sources})}\n\n"
    yield "data: [DONE]\n\n"
