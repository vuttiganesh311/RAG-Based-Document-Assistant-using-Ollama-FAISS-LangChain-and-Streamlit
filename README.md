# GCP_RAG GenAI RAG Application

This folder contains a minimal, production‑lean Retrieval-Augmented Generation (RAG) application designed for **local free usage** and **Google Cloud Run deployment**.

Structure mirrors the specification:

```
GCP_RAG/
  app/            # main python code and Streamlit UI
  data/           # storage for PDFs, cache, vector index, eval data
  infra/          # deployment helpers (gcp_deploy.md, startup.sh)
  tests/          # sample queries
```

Refer to `app/README.md` for quickstart, evaluation instructions and Cloud Run details.

**Next steps:**
1. `cd GCP_RAG/app`
2. Follow local quickstart in `app/README.md`.
3. When ready, use commands in `infra/gcp_deploy.md` to build and deploy to Cloud Run.
