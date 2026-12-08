from functools import lru_cache
from sentence_transformers import SentenceTransformer
from app.core.config import get_settings

class EmbeddingModel:
    """Generate normalized text embeddings on CPU."""
    def __init__(self, model_name: str | None = None):
        settings = get_settings()
        self.model_name = model_name or settings.embedding_model
        self.model = SentenceTransformer(self.model_name, device="cpu")

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        vectors = self.model.encode(texts, batch_size=8, show_progress_bar=False,
                                    normalize_embeddings=True, convert_to_numpy=True)
        return vectors.tolist()

    def embed_query(self, text: str) -> list[float]:
        vector = self.model.encode(text, show_progress_bar=False,
                                   normalize_embeddings=True, convert_to_numpy=True)
        return vector.tolist()

@lru_cache(maxsize=1)
def get_embedding_model() -> EmbeddingModel:
    return EmbeddingModel()
