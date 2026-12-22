from fastapi import FastAPI
from app.api.chat import router as chat_router
from app.api.documents import router as documents_router
from app.api.upload import router as upload_router
from app.core.config import get_settings

settings = get_settings()
settings.upload_dir.mkdir(parents=True, exist_ok=True)
settings.chroma_db_path.mkdir(parents=True, exist_ok=True)

app = FastAPI(title=settings.project_name, version=settings.project_version,
    description="A local-first PDF question-answering application powered by RAG.")
app.include_router(upload_router)
app.include_router(documents_router)
app.include_router(chat_router)

@app.get("/", tags=["health"])
def root():
    return {"name": settings.project_name, "version": settings.project_version, "status": "running"}

@app.get("/health", tags=["health"])
def health():
    return {"status": "healthy"}
