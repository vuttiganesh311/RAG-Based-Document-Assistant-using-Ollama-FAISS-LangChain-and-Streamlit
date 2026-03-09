#!/bin/bash
# Optional startup script to hydrate vector store from GCS when the container starts
set -e
if [ -n "$GCS_BUCKET" ]; then
  echo "Syncing vector store from $GCS_BUCKET..."
  gsutil -m rsync -r gs://$GCS_BUCKET/vector_store /app/data/vector_store || true
fi
# execute the command passed to the container (usually streamlit run ...)
exec "$@"