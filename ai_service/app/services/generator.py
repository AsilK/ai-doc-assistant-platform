import os
import requests
import json
from tenacity import retry, stop_after_attempt, wait_exponential

class Generator:
    def __init__(self):
        self.ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        self.default_model = os.getenv("DEFAULT_MODEL", "llama3.2")

    def generate(self, prompt: str, model: str = "ollama") -> str:
        if model == "ollama":
            return self._generate_ollama(prompt)
        elif model == "gpt-4":
            return self._generate_openai(prompt)
        elif model == "claude-3":
            return self._generate_anthropic(prompt)
        else:
            return self._generate_ollama(prompt) # Default fallback

    @retry(stop=stop_after_attempt(2))
    def _generate_ollama(self, prompt: str) -> str:
        url = f"{self.ollama_host}/api/generate"
        payload = {
            "model": self.default_model,
            "prompt": prompt,
            "stream": False
        }
        try:
            response = requests.post(url, json=payload, timeout=60)
            response.raise_for_status()
            return response.json().get("response", "")
        except requests.exceptions.RequestException as e:
            return f"Error connecting to local AI: {str(e)}"

    def _generate_openai(self, prompt: str) -> str:
        # Placeholder for OpenAI implementation which would use openai sdk
        return "OpenAI integration not fully configured yet, check API keys."

    def _generate_anthropic(self, prompt: str) -> str:
        # Placeholder for Anthropic implementation
        return "Anthropic integration not fully configured yet, check API keys."

    def construct_rag_prompt(self, query: str, context_chunks: list[dict], language: str = "en") -> str:
        # Moved logic to Guardrails class to enforce "Sandwich Defense"
        # This method is kept for interface compatibility if needed, but we should inject Guardrails
        pass
