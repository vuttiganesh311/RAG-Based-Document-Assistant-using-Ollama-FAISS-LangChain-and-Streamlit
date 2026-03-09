import streamlit as st
import sys
import os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from settings import settings
from ingest import ingest_pdfs
from rag_chain import rag_answer
from agent import agent_answer

st.title("RAG Chat App")
st.markdown("*Retrieval Augmented Generation powered by LangChain + Streamlit*")

with st.sidebar:
    st.header("⚙️ Configuration")
    if st.button("🔄 Rebuild Index"):
        with st.spinner("Rebuilding index..."):
            ingest_pdfs(rebuild=True)
        st.success("✅ Index rebuilt")
    model = st.text_input("Model", value=settings.OLLAMA_MODEL)
    if model and model != settings.OLLAMA_MODEL:
        settings.OLLAMA_MODEL = model
    k = st.slider("Top-K Results", 1, 10, settings.RETRIEVER_K)
    use_agent = st.checkbox("Use Agent")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask a question"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    if use_agent:
        answer = agent_answer(prompt)
    else:
        result = rag_answer(prompt, k)
        answer = result['answer']
        sources = result['sources']
        contexts = result['contexts']
        with st.expander("Sources"):
            for source in sources:
                st.write(source)
        with st.expander("Retrieved Context"):
            for context in contexts:
                st.write(context)
    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)