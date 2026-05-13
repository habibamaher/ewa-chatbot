import uuid
from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse
from app.rag.pipeline import answer
from app.core.logger import logger

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint.
    Accepts a user message + optional history, returns RAG-powered answer.
    """
    session_id = request.session_id or str(uuid.uuid4())
    logger.info(f"[{session_id}] [{request.language}] {request.message[:80]}")

    try:
        response_text, sources, show_rating = answer(
            question=request.message,
            language=request.language.value,
            history=request.history,
        )
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

    return ChatResponse(
        answer=response_text,
        sources=sources,
        session_id=session_id,
        language=request.language,
        show_rating=show_rating,
    )
