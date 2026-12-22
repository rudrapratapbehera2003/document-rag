from functools import lru_cache
from typing import Any
import chromadb
from app.core.config import get_settings

class ChromaStore:
    """Persistent local vector store for document chunks."""
    def __init__(self):
        settings = get_settings()
        settings.chroma_db_path.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(settings.chroma_db_path))
        self.collection = self.client.get_or_create_collection(
            name=settings.chroma_collection_name, metadata={"hnsw:space": "cosine"})

    def upsert_chunks(self, chunks: list[dict[str, Any]], embeddings: list[list[float]]) -> int:
        if len(chunks) != len(embeddings):
            raise ValueError("Each chunk must have exactly one embedding.")
        if not chunks:
            return 0
        self.collection.upsert(
            ids=[c["chunk_id"] for c in chunks], embeddings=embeddings,
            documents=[c["text"] for c in chunks],
            metadatas=[{"document_name": c["document_name"],
                        "page_number": int(c["page_number"]),
                        "chunk_index": int(c["chunk_index"])} for c in chunks])
        return len(chunks)

    def search(self, query_embedding: list[float], top_k: int = 4) -> list[dict[str, Any]]:
        total = self.collection.count()
        if total == 0:
            return []
        result = self.collection.query(query_embeddings=[query_embedding],
            n_results=min(top_k, total), include=["documents", "metadatas", "distances"])
        matches = []
        ids = result.get("ids", [[]])[0]
        docs = result.get("documents", [[]])[0]
        metas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        for cid, doc, meta, distance in zip(ids, docs, metas, distances):
            matches.append({"chunk_id": cid, "text": doc,
                            "metadata": meta or {}, "distance": distance})
        return matches

    def list_documents(self) -> list[dict[str, Any]]:
        result = self.collection.get(include=["metadatas"])
        documents: dict[str, set[int]] = {}
        for metadata in result.get("metadatas") or []:
            if metadata:
                name = metadata.get("document_name", "unknown")
                documents.setdefault(name, set()).add(int(metadata.get("page_number", 0)))
        return [{"document_name": name, "indexed_pages": len(pages)}
                for name, pages in sorted(documents.items())]

    def count(self) -> int:
        return self.collection.count()

@lru_cache(maxsize=1)
def get_vector_store() -> ChromaStore:
    return ChromaStore()
