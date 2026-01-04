from langchain.text_splitter import RecursiveCharacterTextSplitter
from app.models.schemas import DocumentChunk

class Chunker:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )

    def chunk_text(self, text: str, metadata: dict = None) -> list[DocumentChunk]:
        chunks = self.splitter.split_text(text)
        return [
            DocumentChunk(text=chunk, metadata=metadata or {})
            for chunk in chunks
        ]
