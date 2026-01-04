from qdrant_client import QdrantClient
from qdrant_client.http import models
from app.models.schemas import DocumentChunk
import os

class Retriever:
    def __init__(self):
        self.client = QdrantClient(
            host=os.getenv("QDRANT_HOST", "localhost"),
            port=int(os.getenv("QDRANT_PORT", 6333))
        )
        self.collection_name = "documents"
        self._ensure_collection()

    def _ensure_collection(self):
        try:
            self.client.get_collection(self.collection_name)
        except:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE)
            )

    def upsert_chunks(self, chunks: list[DocumentChunk], document_id: str):
        points = [
            models.PointStruct(
                id=hash(chunk.text + document_id), # Simple hash ID for demo
                vector=chunk.embedding,
                payload={
                    "text": chunk.text,
                    "document_id": document_id,
                    **chunk.metadata
                }
            )
            for chunk in chunks
        ]
        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )

    def search(self, query_vector: list[float], limit: int = 5, document_ids: list[str] = None):
        query_filter = None
        if document_ids:
            query_filter = models.Filter(
                must=[
                    models.FieldCondition(
                        key="document_id",
                        match=models.MatchAny(any=document_ids)
                    )
                ]
            )

        return self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            query_filter=query_filter,
            limit=limit
        )
