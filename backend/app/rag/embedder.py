"""
Embedder — uses multilingual sentence-transformers (EN + AR)
"""

import json
import time
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.core.config import settings
from app.core.logger import logger

RAW_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "raw"
EN_DATA = RAW_DIR / "ewa_pages.json"
AR_DATA = RAW_DIR / "ewa_pages_ar.json"

EMBED_MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"


def get_chroma_client():
    Path(settings.CHROMA_PATH).mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=settings.CHROMA_PATH)


def load_pages(path: Path, lang: str) -> list[dict]:
    if not path.exists():
        logger.warning(f"No data file for lang={lang}: {path}")
        return []
    with open(path, encoding="utf-8") as f:
        pages = json.load(f)
    for p in pages:
        p.setdefault("lang", lang)
    return pages


def embed_and_store() -> int:
    en_pages = load_pages(EN_DATA, "en")
    ar_pages = load_pages(AR_DATA, "ar")
    all_pages = en_pages + ar_pages

    if not all_pages:
        raise FileNotFoundError("No data found. Run scraper (and translator for AR) first.")

    logger.info(f"Loaded {len(en_pages)} EN pages + {len(ar_pages)} AR pages")

    model = SentenceTransformer(EMBED_MODEL_NAME)
    logger.info(f"Loaded embedding model: {EMBED_MODEL_NAME}")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    client = get_chroma_client()

    # Drop and recreate so the model switch doesn't mix vector spaces
    try:
        client.delete_collection(settings.COLLECTION_NAME)
        logger.info("Dropped existing collection for clean re-embed")
    except Exception:
        pass

    collection = client.get_or_create_collection(
        name=settings.COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    batch_docs, batch_metas, batch_ids = [], [], []

    for page in all_pages:
        lang = page.get("lang", "en")
        chunks = splitter.split_text(page["content"])
        for i, chunk in enumerate(chunks):
            if len(chunk.strip()) < 50:
                continue
            chunk_id = f"{lang}_{page['url'].replace('https://','').replace('/','_')}_{i}"
            batch_docs.append(chunk)
            batch_metas.append({
                "url": page["url"],
                "title": page["title"],
                "chunk_index": i,
                "lang": lang,
            })
            batch_ids.append(chunk_id)

    BATCH = 50
    logger.info(f"Embedding {len(batch_docs)} chunks in batches of {BATCH}...")

    for start in range(0, len(batch_docs), BATCH):
        end = min(start + BATCH, len(batch_docs))
        docs_slice = batch_docs[start:end]
        vectors = model.encode(docs_slice, show_progress_bar=False).tolist()
        collection.add(
            documents=docs_slice,
            embeddings=vectors,
            metadatas=batch_metas[start:end],
            ids=batch_ids[start:end],
        )
        logger.info(f"  Stored chunks {start}–{end}")

    total = collection.count()
    logger.success(f"ChromaDB now has {total} chunks (EN + AR)")
    return total


if __name__ == "__main__":
    embed_and_store()
