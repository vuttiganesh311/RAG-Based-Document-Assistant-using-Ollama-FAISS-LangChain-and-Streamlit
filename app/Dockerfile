FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN apt-get update && apt-get install -y tesseract-ocr && rm -rf /var/lib/apt/lists/*

# copy startup script for GCS sync (provided in the same folder)
COPY startup.sh /app/startup.sh
RUN chmod +x /app/startup.sh || true

COPY . .

# default port can be overridden by Cloud Run
ENV PORT=8501
EXPOSE ${PORT}

# entrypoint and command defined below

ENTRYPOINT ["/app/startup.sh"]
CMD ["streamlit", "run", "app/app.py", "--server.address", "0.0.0.0", "--server.port", "$PORT"]