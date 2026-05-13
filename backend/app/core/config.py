from pydantic_settings import BaseSettings
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    # App
    APP_NAME: str = "EWA Chatbot API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Ollama / LLaMA
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    LLM_MODEL: str = "llama3.1"
    EMBED_MODEL: str = "nomic-embed-text"

    # ChromaDB
    CHROMA_PATH: str = str(BASE_DIR / "data" / "chroma")
    COLLECTION_NAME: str = "ewa_knowledge"

    # RAG
    TOP_K: int = 5
    CHUNK_SIZE: int = 512
    CHUNK_OVERLAP: int = 64
    MAX_TOKENS: int = 256
    TEMPERATURE: float = 0.2

    GEMINI_API_KEY: str = ""
    
    # CORS
    ALLOWED_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
