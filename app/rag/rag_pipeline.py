from app.core.config import get_settings
from app.embeddings.embedding_model import get_embedding_model
from app.ingestion.chunker import TextChunker
from app.ingestion.pdf_loader import PDFLoader
from app.ingestion.text_cleaner import TextCleaner
from app.llm.ollama_client import OllamaClient
from app.llm.prompt_template import build_rag_prompt
from app.vectorstore.chroma_store import get_vector_store

class RAGPipeline:
    """Coordinate PDF ingestion, retrieval, and grounded generation."""
    def ingest_pdf(self, file_path: str) -> dict:
        settings = get_settings()
        pages = PDFLoader().load_pdf(file_path)
        cleaned = TextCleaner().clean_pages(pages)
        chunks = TextChunker(chunk_size=settings.chunk_size,
                             chunk_overlap=settings.chunk_overlap).chunk_pages(cleaned)
        if not chunks:
            raise ValueError("The PDF did not produce any usable text chunks.")
        vectors = get_embedding_model().embed_documents([c["text"] for c in chunks])
        stored = get_vector_store().upsert_chunks(chunks, vectors)
        return {"document_name": pages[0]["document_name"],
                "pages_extracted": len(pages), "chunks_indexed": stored}

    def answer_question(self, question: str) -> dict:
        settings = get_settings()
        vector = get_embedding_model().embed_query(question)
        matches = get_vector_store().search(vector, top_k=settings.top_k)
        if not matches:
            return {"answer": "No documents have been indexed yet. Upload a text-based PDF first.",
                    "sources": []}
        answer = OllamaClient().generate(build_rag_prompt(question, matches))
        sources, seen = [], set()
        for match in matches:
            metadata = match["metadata"]
            key = (metadata.get("document_name"), metadata.get("page_number"))
            if key not in seen:
                seen.add(key)
                sources.append({"document_name": key[0], "page_number": key[1],
                                "distance": match["distance"]})
        return {"answer": answer, "sources": sources}
