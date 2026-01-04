from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import query, documents

app = FastAPI(
    title="AI Document Adviser Service",
    description="Python microservice for RAG, embedding generation, and LLM interaction",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the .NET API container (or client)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ai_service"}

# Include routers
app.include_router(query.router)
app.include_router(documents.router)
