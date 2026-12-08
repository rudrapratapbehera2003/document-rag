from fastapi import APIRouter
from app.vectorstore.chroma_store import get_vector_store

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])

@router.get("")
def list_documents():
    store = get_vector_store()
    return {"documents": store.list_documents(), "total_chunks": store.count()}
