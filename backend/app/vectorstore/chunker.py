import re
from app.ingestion.base import ContentItem


def _sentence_split(text: str) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks, current = [], ""
    for sent in sentences:
        if len(current) + len(sent) + 1 <= 512:
            current = f"{current} {sent}".strip() if current else sent
        else:
            if current:
                chunks.append(current)
            current = sent
    if current:
        chunks.append(current)
    return chunks or [text]


def chunk(item: ContentItem) -> list[dict]:
    text = item.content
    if len(text) < 300:
        raw_chunks = [text]
    elif len(text) <= 1500:
        raw_chunks = [p.strip() for p in text.split("\n\n") if p.strip()] or [text]
    else:
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        raw_chunks = []
        for para in paragraphs:
            if len(para) > 512:
                raw_chunks.extend(_sentence_split(para))
            else:
                raw_chunks.append(para)

    return [
        {
            "id": f"{item.id}_{i}",
            "content": c,
            "chunk_index": i,
            "total_chunks": len(raw_chunks),
            "platform": item.platform,
            "content_type": item.content_type,
            "date": item.date,
            "url": item.url or "",
        }
        for i, c in enumerate(raw_chunks)
    ]
