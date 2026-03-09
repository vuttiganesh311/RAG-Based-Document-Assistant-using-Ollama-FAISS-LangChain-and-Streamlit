# GenAI RAG Application

A minimal, production-lean RAG application that runs free locally and can optionally deploy to GCP Cloud Run.

## Quickstart (Local)

1. Create a virtual environment and install dependencies: `pip install -r app/requirements.txt`
2. Install Ollama and pull a model: `ollama pull mistral` (or `llama3`)
3. Add PDF files to `data/pdfs/`
4. Run ingestion: `python -m app.ingest --rebuild`
5. Start the Streamlit UI: `PYTHONPATH=. streamlit run app/app.py`

## Features

- Ingests PDFs with text, tables (as Markdown), and OCR for images
- Chunks and embeds content into FAISS vector store
- Answers questions via LangChain RAG with inline citations `[source:page]`
- Includes a LangChain Agent that can call a retriever tool
- Uses local Ollama LLM (default `mistral`); can switch to OpenAI or Vertex by setting `LLM_BACKEND` and providing API keys via environment or Secret Manager
- SQLite caching for responses and embeddings
- Streamlit chat UI with sources and retrieved context
- Evaluation using Ragas (faithfulness, answer relevancy, context precision/recall)

## Tables Extraction

Tables are extracted from PDFs using pdfplumber and converted to Markdown format for better readability and embedding.

## OCR Optionality

Image OCR is performed using pytesseract if available. If tesseract is not installed, OCR blocks are skipped gracefully.

## FAISS Vector Store

Content is stored in a local FAISS index in `data/vector_store/`. The index is built during ingestion and loaded for retrieval.

## Running Evaluation

1. Create `data/eval/eval_qa.csv` with columns: `question`, `ground_truth` (optional), `reference_context` (optional)
2. Run: `python app/evaluate.py`
3. Results saved to `data/eval/report.csv`

## Troubleshooting

- **Tesseract not found**: Install tesseract-ocr from your package manager. OCR will be skipped if not available.
- **FAISS deserialization error**: Ensure the vector store was saved correctly; rebuild with `--rebuild`.
- **Missing fonts in PDFs**: PyMuPDF handles most fonts, but some may require additional system fonts.
- **Ollama connection**: Ensure Ollama is running and the model is pulled.

## GCP Cloud Run Deployment

Follow the copy/paste commands in `../infra/gcp_deploy.md` for full instructions.  
The service listens on the `$PORT` environment variable (Cloud Run sets this automatically).  
An optional `startup.sh` script in the image can hydrate the FAISS index from a GCS bucket if you prefer not to bake it in the container.

1. Build Docker image:
   ```bash
   docker build -t rag-app ./app
   ```
2. Push to Artifact Registry (see `infra/gcp_deploy.md`).
3. Deploy to Cloud Run, passing relevant env vars such as `VECTOR_DIR` and `OLLAMA_MODEL`.
4. Back up or sync the index with Cloud Storage as needed.
5. Free tier usage is limited; monitor your project billing.

Local development continues to use `.env` for configuration; Cloud Run uses service-level env vars.

## Sample Questions

See `tests/sample_questions.txt` for example queries to test the system.