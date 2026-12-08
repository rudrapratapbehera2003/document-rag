from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, File, HTTPException, UploadFile
from app.core.config import get_settings
from app.rag.rag_pipeline import RAGPipeline

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    settings = get_settings()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(file.filename).name
    # A unique directory avoids collisions while preserving the original PDF filename in metadata.
    stored_path = settings.upload_dir / uuid4().hex / safe_name
    stored_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        content = await file.read()
        if not content:
            raise HTTPException(status_code=400, detail="The uploaded file is empty.")
        stored_path.write_bytes(content)
        result = RAGPipeline().ingest_pdf(str(stored_path))
        return {"message": "Document indexed successfully.", **result}
    except HTTPException:
        raise
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Document processing failed: {exc}") from exc
    finally:
        await file.close()
