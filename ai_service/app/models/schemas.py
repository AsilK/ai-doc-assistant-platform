from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class DocumentChunk(BaseModel):
    text: str
    metadata: dict
    embedding: Optional[List[float]] = None

class QueryRequest(BaseModel):
    query: str
    document_ids: Optional[List[str]] = None
    language: str = "en"
    model: str = "ollama"

class Source(BaseModel):
    text: str
    score: float
    document_id: str
    page_number: Optional[int] = None

class QueryResponse(BaseModel):
    answer: str
    sources: List[Source]
    model_used: str
    latency_ms: float
    cost_usd: float
    retrieval_score: float
