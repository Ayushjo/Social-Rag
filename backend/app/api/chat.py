from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.rag.chain import stream_answer

router = APIRouter()


@router.get("/chat")
async def chat(q: str):
    return StreamingResponse(
        stream_answer(q),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Access-Control-Allow-Origin": "*",
        },
    )
