from app.llm.prompt_template import build_rag_prompt


def test_prompt_includes_question_and_source_metadata():
    chunks = [
        {
            "text": "Retrieval augmented generation combines retrieval with generation.",
            "metadata": {"document_name": "rag-guide.pdf", "page_number": 3},
        }
    ]

    prompt = build_rag_prompt("What is RAG?", chunks)

    assert "What is RAG?" in prompt
    assert "rag-guide.pdf, page 3" in prompt
    assert "Retrieval augmented generation" in prompt
    assert "Do not invent facts" in prompt


def test_prompt_handles_empty_context():
    prompt = build_rag_prompt("What is in the document?", [])

    assert "What is in the document?" in prompt
    assert "CONTEXT:" in prompt
