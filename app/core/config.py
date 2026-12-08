from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    project_name: str = "DocuMind"
    project_version: str = "1.0.0"
    debug: bool = False
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:1b"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    chroma_db_path: Path = PROJECT_ROOT / "data" / "chroma_db"
    chroma_collection_name: str = "documind_documents"
    upload_dir: Path = PROJECT_ROOT / "data" / "uploads"
    database_url: str = "sqlite:///./data/documind.db"
    # Character counts, not tokenizer token counts.
    chunk_size: int = 800
    chunk_overlap: int = 120
    top_k: int = 4

@lru_cache
def get_settings() -> Settings:
    return Settings()
