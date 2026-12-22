import ollama
from app.core.config import get_settings

class OllamaClient:
    """Client wrapper around the local Ollama service."""
    def __init__(self):
        settings = get_settings()
        self.model_name = settings.ollama_model
        self.client = ollama.Client(host=settings.ollama_base_url)

    def generate(self, prompt: str) -> str:
        try:
            response = self.client.chat(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                options={"temperature": 0.2},
            )
            return response.message.content.strip()
        except Exception as exc:
            raise RuntimeError(
                f"Ollama is unavailable or model '{self.model_name}' is not installed."
            ) from exc
