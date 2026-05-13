import httpx
from fastapi import APIRouter
from app.models.schemas import HealthResponse
from app.core.config import settings
from app.rag.retriever import get_collection_count

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health():
    # Check Ollama
    ollama_ok = False
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            r = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
            ollama_ok = r.status_code == 200
    except Exception:
        pass

    # Check ChromaDB
    doc_count = 0
    chroma_ok = False
    try:
        doc_count = get_collection_count()
        chroma_ok = doc_count > 0
    except Exception:
        pass

    return HealthResponse(
        status="ok" if (ollama_ok and chroma_ok) else "degraded",
        ollama_connected=ollama_ok,
        chromadb_ready=chroma_ok,
        documents_count=doc_count,
        version=settings.APP_VERSION,
    )
