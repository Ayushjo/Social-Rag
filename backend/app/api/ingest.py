import tempfile
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.ingestion import get_parser
from app.vectorstore.chunker import chunk
from app.vectorstore.embedder import embed_batch
from app.vectorstore.store import filter_new, upsert

router = APIRouter()


@router.post("/ingest")
async def ingest(file: UploadFile = File(...)):
    try:
        parser = get_parser(file.filename)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    content = await file.read()
    with tempfile.NamedTemporaryFile(suffix=Path(file.filename).suffix, delete=False) as tmp:
        tmp.write(content)
        tmp_path = Path(tmp.name)

    try:
        items = list(parser.parse(tmp_path))
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to parse file: {e}")
    finally:
        tmp_path.unlink(missing_ok=True)

    all_chunks = [c for item in items for c in chunk(item)]
    if not all_chunks:
        return {"total": 0, "new": 0, "skipped": 0, "message": "No content found in file"}

    new_ids = set(filter_new([c["id"] for c in all_chunks]))
    new_chunks = [c for c in all_chunks if c["id"] in new_ids]

    try:
        if new_chunks:
            embedded = await embed_batch(new_chunks)
            upsert(embedded)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Embedding/storage failed: {e}")

    return {
        "total": len(all_chunks),
        "new": len(new_chunks),
        "skipped": len(all_chunks) - len(new_chunks),
    }
