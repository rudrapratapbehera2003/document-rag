from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.rag.rag_pipeline import RAGPipeline

router = APIRouter(prefix="/api/v1/chat", tags=["chat"])

class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)

@router.post("")
def chat(request: ChatRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    try:
        return RAGPipeline().answer_question(question)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
