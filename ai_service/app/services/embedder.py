import os
from sentence_transformers import SentenceTransformer
import openai
from tenacity import retry, stop_after_attempt, wait_exponential

class Embedder:
    def __init__(self):
        # Local model for default (cheap, fast)
        self.local_model = SentenceTransformer('all-MiniLM-L6-v2') 
        # In production would use 'nomic-embed-text' via Ollama

    def get_embedding(self, text: str, model: str = "local") -> list[float]:
        if model == "openai":
            return self._get_openai_embedding(text)
        return self.local_model.encode(text).tolist()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def _get_openai_embedding(self, text: str) -> list[float]:
        response = openai.embeddings.create(
            input=text,
            model="text-embedding-3-small"
        )
        return response.data[0].embedding
