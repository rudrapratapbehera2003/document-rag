# DocuMind — Local PDF RAG Assistant

DocuMind is a local-first PDF question-answering application. Upload a text-based PDF, index its content, and ask questions grounded in the document. Answers include source document and page references.

## Architecture

Streamlit UI -> FastAPI -> PDF Loader -> Text Cleaner -> Text Chunker -> Sentence Transformers -> ChromaDB
FastAPI chat -> Query Embedding -> Similarity Search -> Prompt with source context -> Local Ollama LLM -> Answer with sources

## Technology

- Python 3.10+
- FastAPI and Uvicorn
- Streamlit and Requests
- PyMuPDF
- Sentence Transformers: sentence-transformers/all-MiniLM-L6-v2
- ChromaDB persistent local storage
- Ollama: llama3.2:1b by default
- Pytest

The embedding model runs on CPU. Its first use downloads model files. Ollama is installed separately.

## Windows setup (Command Prompt)

1. Clone the repository and enter the development branch:

    git clone https://github.com/rudrapratapbehera2003/document-rag.git
    cd document-rag
    git checkout development

2. Install Python 3.10 or newer, then install dependencies:

    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt

A virtual environment is optional. For isolated development, create it with python -m venv .venv and activate it with .venv\Scripts\activate before installing requirements.

3. Create your local environment file:

    copy .env.example .env

4. Install Ollama from https://ollama.com/download/windows. Open a separate Command Prompt and run:

    ollama pull llama3.2:1b
    ollama run llama3.2:1b

Keep Ollama running. If this model is too slow or memory-heavy, use a smaller Ollama model and update OLLAMA_MODEL in .env.

5. Start the FastAPI backend in another Command Prompt:

    python -m uvicorn main:app --reload

Check http://127.0.0.1:8000/health and http://127.0.0.1:8000/docs.

6. Start Streamlit in a third Command Prompt:

    python -m streamlit run app/frontend/streamlit_app.py

Open the local URL printed by Streamlit, normally http://localhost:8501.

## How to use

1. Upload a text-based PDF in the sidebar.
2. Select Index document and wait for indexing to finish.
3. Ask a question in the chat box.
4. Expand Sources under the answer to see source filenames and page numbers.

Scanned/image-only PDFs are not OCR-processed in this version.

## Tests

    python -m pytest tests -v

## Local data and privacy

Uploaded PDFs and ChromaDB data are stored in data/uploads and data/chroma_db. These runtime files are ignored by Git. The embedding model is downloaded to the local Hugging Face cache. With a local Ollama installation, generation runs on your machine.

## Current limitations

- Text-based PDFs only; OCR is not included.
- Chunking uses character counts, not tokenizer token counts. Validate chunk length against the embedding tokenizer before production use.
- SQLite settings are reserved for a future metadata and chat-history module; this MVP uses ChromaDB metadata for the document list.
- No authentication or multi-user isolation. Run on localhost only.
