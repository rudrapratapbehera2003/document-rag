import os
import requests
import streamlit as st

API_BASE_URL = os.getenv("DOCUMIND_API_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="DocuMind | Document Assistant", page_icon="📚", layout="wide")
st.title("DocuMind")
st.caption("Ask questions about your PDF documents using local RAG.")

with st.sidebar:
    st.header("Knowledge base")
    uploaded_file = st.file_uploader("Upload a PDF", type=["pdf"])
    if st.button("Index document", disabled=uploaded_file is None):
        with st.spinner("Extracting, chunking, and indexing your PDF..."):
            try:
                response = requests.post(
                    f"{API_BASE_URL}/api/v1/documents/upload",
                    files={"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")},
                    timeout=600)
                response.raise_for_status()
                result = response.json()
                st.success(f"Indexed {result['chunks_indexed']} chunks from {result['pages_extracted']} pages.")
            except requests.RequestException as exc:
                st.error(f"Upload failed: {exc}")
    st.divider()
    st.subheader("Indexed documents")
    if st.button("Refresh documents"):
        st.rerun()
    try:
        response = requests.get(f"{API_BASE_URL}/api/v1/documents", timeout=15)
        response.raise_for_status()
        documents = response.json()["documents"]
        if not documents:
            st.info("No documents indexed yet.")
        for document in documents:
            st.write(f"**{document['document_name']}** ({document['indexed_pages']} indexed pages)")
    except requests.RequestException:
        st.warning("API is unavailable. Start the FastAPI server first.")

if "messages" not in st.session_state:
    st.session_state.messages = []
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("Sources"):
                for source in message["sources"]:
                    st.write(f"- {source['document_name']} — page {source['page_number']}")

question = st.chat_input("Ask a question about your documents...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Searching your documents and generating an answer..."):
            try:
                response = requests.post(f"{API_BASE_URL}/api/v1/chat",
                    json={"question": question}, timeout=300)
                response.raise_for_status()
                result = response.json()
                answer, sources = result["answer"], result.get("sources", [])
                st.markdown(answer)
                if sources:
                    with st.expander("Sources"):
                        for source in sources:
                            st.write(f"- {source['document_name']} — page {source['page_number']}")
                st.session_state.messages.append({"role": "assistant", "content": answer, "sources": sources})
            except requests.RequestException as exc:
                error = f"Could not contact DocuMind API: {exc}"
                st.error(error)
                st.session_state.messages.append({"role": "assistant", "content": error})
