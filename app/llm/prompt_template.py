def build_rag_prompt(question: str, context_chunks: list[dict]) -> str:
    """Build a grounded prompt with explicit source references."""
    parts = []
    for index, chunk in enumerate(context_chunks, start=1):
        metadata = chunk.get("metadata", {})
        source = metadata.get("document_name", "Unknown document")
        page = metadata.get("page_number", "Unknown")
        parts.append(f"[Source {index}: {source}, page {page}]\n{chunk['text']}")
    context = "\n\n".join(parts)
    return f"""You are DocuMind, a careful document question-answering assistant.
Answer using only the CONTEXT below. If the answer is not present, say so.
Do not invent facts. Cite factual claims using [Source N].
Be concise and distinguish facts from uncertainty.

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:"""
