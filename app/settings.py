import os
from dotenv import load_dotenv

load_dotenv(override=True)

LLM_BACKEND = os.getenv("LLM_BACKEND", "ollama")  # ollama | openai | vertex
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")
EMBEDDINGS_MODEL = "fake"  # Using FakeEmbeddings only - no HuggingFace downloads
VECTOR_DIR = os.getenv("VECTOR_DIR", "./data/vector_store")
CACHE_DB = os.getenv("CACHE_DB", "./data/cache/lc_cache.db")
RETRIEVER_K = int(os.getenv("RETRIEVER_K", "5"))
PDF_DIR = os.getenv("PDF_DIR", "./data/pdfs")
# Optional keys for other LLM backends
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
VERTEX_API_KEY = os.getenv("VERTEX_API_KEY")
VERTEX_MODEL = os.getenv("VERTEX_MODEL", "text-bison@001")

# Ensure directories exist
for dir_path in [VECTOR_DIR, os.path.dirname(CACHE_DB), PDF_DIR, "./data/eval"]:
    os.makedirs(dir_path, exist_ok=True)

# Create simple namespace for backwards compatibility
class _Settings:
    LLM_BACKEND = LLM_BACKEND
    OLLAMA_MODEL = OLLAMA_MODEL
    EMBEDDINGS_MODEL = EMBEDDINGS_MODEL
    VECTOR_DIR = VECTOR_DIR
    CACHE_DB = CACHE_DB
    RETRIEVER_K = RETRIEVER_K
    PDF_DIR = PDF_DIR
    OPENAI_API_KEY = OPENAI_API_KEY
    VERTEX_API_KEY = VERTEX_API_KEY
    VERTEX_MODEL = VERTEX_MODEL

settings = _Settings()