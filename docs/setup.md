# EWA Chatbot — Setup Guide

## Prerequisites

| Tool | Version | Install |
|---|---|---|
| Python | 3.11+ | https://python.org |
| Node.js | 18+ | https://nodejs.org |
| Ollama | latest | https://ollama.com |

---

## Step 1: Ollama + Models

```bash
# macOS / Linux
curl -fsSL https://ollama.com/install.sh | sh

# Pull models
ollama pull llama3.1          # ~4.7 GB — chat model
ollama pull nomic-embed-text  # ~274 MB — embeddings

# Verify
ollama list
```

---

## Step 2: Backend

```bash
cd ewa-chatbot/backend

# Virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Build knowledge base (runs once)
python -m app.rag.scraper       # ~5 min — scrapes EWA website
python -m app.rag.embedder      # ~10 min — embeds and stores chunks

# Start API server
uvicorn main:app --reload --port 8000
```

The API will be live at `http://localhost:8000`
Swagger docs at `http://localhost:8000/docs`

---

## Step 3: Frontend

```bash
cd ewa-chatbot/frontend

npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Step 4: Verify Everything

Visit `http://localhost:8000/api/health` — you should see:

```json
{
  "status": "ok",
  "ollama_connected": true,
  "chromadb_ready": true,
  "documents_count": 1200,
  "version": "1.0.0"
}
```

---

## Updating the Knowledge Base

When EWA updates their website, re-run:

```bash
cd backend
python -m app.rag.scraper   # fresh crawl
python -m app.rag.embedder  # re-embed
```

To clear the old vector store first:

```bash
rm -rf data/chroma
python -m app.rag.embedder
```

---

## Environment Variables (`.env`)

```env
OLLAMA_BASE_URL=http://localhost:11434
LLM_MODEL=llama3.1
EMBED_MODEL=nomic-embed-text
TOP_K=5
TEMPERATURE=0.2
DEBUG=false
```

---

## Troubleshooting

**Ollama not connecting:**
```bash
ollama serve   # start Ollama daemon manually
```

**ChromaDB error:**
```bash
rm -rf backend/data/chroma
python -m app.rag.embedder
```

**Scraper returns 0 pages:**
- EWA website may block scrapers; run with VPN or from Bahrain IP
- Check `backend/data/raw/ewa_pages.json` exists and has content

**Slow responses:**
- LLaMA 3.1 needs at least 8 GB RAM
- Consider `llama3.1:8b` for faster inference
- Or use `mistral` as a lighter alternative
