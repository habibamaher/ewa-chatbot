"""
Translate English EWA pages to Arabic using local Ollama.
Run once: python -m app.rag.translator
"""

import json
import time
from pathlib import Path
import requests
from app.core.config import settings
from app.core.logger import logger

RAW_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "raw"
INPUT_FILE = RAW_DIR / "ewa_pages.json"
OUTPUT_FILE = RAW_DIR / "ewa_pages_ar.json"

TRANSLATE_PROMPT = (
    "Translate the following English text to Modern Standard Arabic (فصحى). "
    "Return ONLY the Arabic translation, no explanations, no English.\n\n"
    "Text to translate:\n{text}"
)


def translate_text(text: str) -> str:
    resp = requests.post(
        f"{settings.OLLAMA_BASE_URL}/api/chat",
        json={
            "model": settings.LLM_MODEL,
            "messages": [{"role": "user", "content": TRANSLATE_PROMPT.format(text=text)}],
            "stream": False,
            "options": {"temperature": 0.1, "num_predict": 2048, "num_ctx": 4096},
        },
        timeout=300,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()


def translate_all():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Run scraper first: {INPUT_FILE} not found")

    with open(INPUT_FILE, encoding="utf-8") as f:
        pages = json.load(f)

    # Resume from partial output if it exists
    done_urls = set()
    ar_pages = []
    if OUTPUT_FILE.exists():
        with open(OUTPUT_FILE, encoding="utf-8") as f:
            ar_pages = json.load(f)
        done_urls = {p["url"] for p in ar_pages}
        logger.info(f"Resuming — {len(done_urls)} pages already translated")

    remaining = [p for p in pages if p["url"] not in done_urls]
    logger.info(f"Translating {len(remaining)} pages...")

    for i, page in enumerate(remaining, 1):
        logger.info(f"[{i}/{len(remaining)}] {page['url']}")
        try:
            ar_content = translate_text(page["content"])
            ar_title = translate_text(page["title"])
            ar_pages.append({
                "url": page["url"],
                "title": ar_title,
                "content": ar_content,
                "lang": "ar",
            })
            # Save after each page so we can resume on crash
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                json.dump(ar_pages, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to translate {page['url']}: {e}")
            time.sleep(2)
            continue

    logger.success(f"Translation complete — {len(ar_pages)} pages saved to {OUTPUT_FILE}")
    return ar_pages


if __name__ == "__main__":
    translate_all()
