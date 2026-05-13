from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class Language(str, Enum):
    EN = "en"
    AR = "ar"


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    language: Language = Language.EN
    session_id: Optional[str] = None
    history: list[dict] = Field(default_factory=list)

    class Config:
        json_schema_extra = {
            "example": {
                "message": "How do I report a water leak?",
                "language": "en",
                "session_id": "abc123",
                "history": [],
            }
        }


class Source(BaseModel):
    title: str
    url: str
    snippet: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source] = []
    session_id: str
    language: Language
    show_rating: bool = False


class HealthResponse(BaseModel):
    status: str
    ollama_connected: bool
    chromadb_ready: bool
    documents_count: int
    version: str
