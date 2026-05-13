"""
EWA Website Scraper
Crawls https://www.ewa.bh/en (English) and https://www.ewa.bh/ar (Arabic).
"""

import json
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from app.core.logger import logger
from app.core.config import settings

OUTPUT_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "raw"

SEED_URLS_EN = [
    "https://www.ewa.bh/en",
    "https://www.ewa.bh/en/AboutUs",
    "https://www.ewa.bh/en/OurServices",
    "https://www.ewa.bh/en/Customers",
    "https://www.ewa.bh/en/Customers/WaterLeakReport",
    "https://www.ewa.bh/en/Customers/ReportFault",
    "https://www.ewa.bh/en/Customers/BillPayment",
    "https://www.ewa.bh/en/Customers/NewConnection",
    "https://www.ewa.bh/en/Customers/CustomerServices",
    "https://www.ewa.bh/en/OurServices/Water",
    "https://www.ewa.bh/en/OurServices/Electricity",
    "https://www.ewa.bh/en/MediaCenter",
    "https://www.ewa.bh/en/Contact",
    "https://www.ewa.bh/en/FAQs",
    "https://www.ewa.bh/en/Tenders",
    "https://www.ewa.bh/en/Projects",
    "https://www.ewa.bh/en/Statistics",
]

SEED_URLS_AR = [
    "https://www.ewa.bh/ar",
    "https://www.ewa.bh/ar/AboutUs",
    "https://www.ewa.bh/ar/OurServices",
    "https://www.ewa.bh/ar/Customers",
    "https://www.ewa.bh/ar/Customers/WaterLeakReport",
    "https://www.ewa.bh/ar/Customers/ReportFault",
    "https://www.ewa.bh/ar/Customers/BillPayment",
    "https://www.ewa.bh/ar/Customers/NewConnection",
    "https://www.ewa.bh/ar/Customers/CustomerServices",
    "https://www.ewa.bh/ar/OurServices/Water",
    "https://www.ewa.bh/ar/OurServices/Electricity",
    "https://www.ewa.bh/ar/MediaCenter",
    "https://www.ewa.bh/ar/Contact",
    "https://www.ewa.bh/ar/FAQs",
    "https://www.ewa.bh/ar/Tenders",
    "https://www.ewa.bh/ar/Projects",
    "https://www.ewa.bh/ar/Statistics",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; EWAChatbot/1.0; educational-research)",
    "Accept-Language": "ar,en;q=0.8",
}


def is_valid_ewa_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.netloc in ("www.ewa.bh", "ewa.bh") and parsed.scheme in ("http", "https")


def extract_page_content(url: str, lang: str, session: requests.Session) -> dict | None:
    try:
        resp = session.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except Exception as e:
        logger.warning(f"Failed to fetch {url}: {e}")
        return None

    soup = BeautifulSoup(resp.text, "lxml")

    for tag in soup(["script", "style", "nav", "footer", "header", "noscript", "aside"]):
        tag.decompose()

    title = soup.title.get_text(strip=True) if soup.title else url

    content_blocks = []
    for tag in soup.find_all(["h1", "h2", "h3", "h4", "p", "li", "td", "th"]):
        text = tag.get_text(" ", strip=True)
        if len(text) > 30:
            content_blocks.append(text)

    if not content_blocks:
        return None

    lang_path = f"/{lang}"
    links = []
    for a in soup.find_all("a", href=True):
        href = urljoin(url, a["href"])
        if is_valid_ewa_url(href) and lang_path in href:
            links.append(href.split("#")[0].rstrip("/"))

    return {
        "url": url,
        "title": title,
        "content": "\n".join(content_blocks),
        "lang": lang,
        "links": list(set(links)),
    }


def scrape_lang(seed_urls: list[str], lang: str, out_file: Path, max_pages: int = 80) -> list[dict]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    visited = set()
    queue = list(seed_urls)
    results = []

    session = requests.Session()
    session.headers.update(HEADERS)

    logger.info(f"Starting EWA scrape [{lang.upper()}] — max {max_pages} pages")

    while queue and len(visited) < max_pages:
        url = queue.pop(0)
        if url in visited:
            continue
        visited.add(url)

        logger.info(f"[{len(visited)}/{max_pages}] Scraping: {url}")
        data = extract_page_content(url, lang, session)

        if data:
            results.append(data)
            for link in data["links"]:
                if link not in visited and link not in queue:
                    queue.append(link)

        time.sleep(0.5)

    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    logger.success(f"Scraped {len(results)} {lang.upper()} pages → {out_file}")
    return results


def scrape(max_pages: int = 150) -> list[dict]:
    en = scrape_lang(SEED_URLS_EN, "en", OUTPUT_DIR / "ewa_pages.json", max_pages)
    ar = scrape_lang(SEED_URLS_AR, "ar", OUTPUT_DIR / "ewa_pages_ar.json", max_pages)
    return en + ar


if __name__ == "__main__":
    scrape()
