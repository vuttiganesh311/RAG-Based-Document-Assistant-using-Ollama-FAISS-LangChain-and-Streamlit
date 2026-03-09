"""
Main Streamlit application - wrapper to avoid module import issues.
Run from GCP_RAG directory: PYTHONPATH=. streamlit run streamlit_app.py
"""
import sys
import os

# Ensure current directory is in path for imports
if '.' not in sys.path:
    sys.path.insert(0, '.')

# Now import the actual app logic
from app.app import st, settings, ingest_pdfs, rag_answer, agent_answer

# Run the app
st.title("RAG Chat App")

with st.sidebar:
    if st.button("Rebuild Index"):
        ingest_pdfs(rebuild=True)
        st.success("Index rebuilt")
    model = st.text_input("Model", value=settings.OLLAMA_MODEL)
    if model and model != settings.OLLAMA_MODEL:
        settings.OLLAMA_MODEL = model
    k = st.slider("Top-K", 1, 10, settings.RETRIEVER_K)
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
