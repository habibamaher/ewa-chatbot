"""
Retriever — multilingual sentence-transformers (EN + AR)
"""

from dataclasses import dataclass
import chromadb
from sentence_transformers import SentenceTransformer
from app.core.config import settings
from app.core.logger import logger

EMBED_MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

@dataclass
class RetrievedChunk:
    text: str
    url: str
    title: str
    score: float

_client = None
_collection = None
_model = None


def _get_components():
    global _client, _collection, _model
    if _collection is None:
        _client = chromadb.PersistentClient(path=settings.CHROMA_PATH)
        _collection = _client.get_or_create_collection(
            name=settings.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        _model = SentenceTransformer(EMBED_MODEL_NAME)
    return _collection, _model


def retrieve(query: str, top_k: int = None, language: str = "en") -> list[RetrievedChunk]:
    k = top_k or settings.TOP_K
    collection, model = _get_components()

    try:
        query_vector = model.encode(query).tolist()
        results = collection.query(
            query_embeddings=[query_vector],
            n_results=k,
            where={"lang": language},
            include=["documents", "metadatas", "distances"],
        )
        # Fall back to no language filter if collection lacks lang metadata
        if not results["documents"][0]:
            results = collection.query(
                query_embeddings=[query_vector],
                n_results=k,
                include=["documents", "metadatas", "distances"],
            )
    except Exception as e:
        logger.error(f"Retrieval error: {e}")
        # Reset cache in case the collection was rebuilt externally
        global _client, _collection, _model
        _client = _collection = _model = None
        return []

    chunks = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        chunks.append(RetrievedChunk(
            text=doc,
            url=meta.get("url", ""),
            title=meta.get("title", "EWA"),
            score=1.0 - dist,
        ))

    return chunks


def get_collection_count() -> int:
    try:
        collection, _ = _get_components()
        return collection.count()
    except Exception:
        return 0
