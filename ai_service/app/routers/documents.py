from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from app.services.chunker import Chunker
from app.services.embedder import Embedder
from app.services.retriever import Retriever
from app.models.schemas import DocumentChunk
import shutil
import os

router = APIRouter(prefix="/documents", tags=["documents"])

chunker = Chunker()
embedder = Embedder()
retriever = Retriever()

@router.post("/process")
async def process_document(
    background_tasks: BackgroundTasks,
    file_path: str = Form(...),
    document_id: str = Form(...)
):
    # This endpoint assumes the file is already on disk (shared volume) or sent path
    # For now, let's assume we read the text directly if it's text, or need to extract.
    # To simplify, we'll pretend the .NET backend sends the raw text or we read it.
    
    background_tasks.add_task(process_doc_task, file_path, document_id)
    return {"status": "processing_started", "document_id": document_id}

async def process_doc_task(file_path: str, document_id: str):
    try:
        # Mock reading file content - in real app use unstructured/pypdf
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
        
        # 1. Chunk
        chunks = chunker.chunk_text(text, metadata={"filename": os.path.basename(file_path)})
        
        # 2. Embed
        for chunk in chunks:
            chunk.embedding = embedder.get_embedding(chunk.text)
            
        # 3. Index
        retriever.upsert_chunks(chunks, document_id)
        print(f"Document {document_id} processed successfully")
        
    except Exception as e:
        print(f"Error processing document {document_id}: {str(e)}")
