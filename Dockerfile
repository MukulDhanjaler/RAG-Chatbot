# ─────────────────────────────────────────────
# Air India RAG Chatbot — Dockerfile
# Runs on Hugging Face Spaces (port 7860, free tier)
# ─────────────────────────────────────────────

FROM python:3.11-slim

# System deps for pypdf / chromadb
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Install Python dependencies first (layer cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY main.py .
COPY app.py .

# Copy pre-built ChromaDB vector store (already populated)
COPY chroma_vectorestore/ ./chroma_vectorestore/

# Copy the frontend
COPY static/ ./static/

# Hugging Face Spaces runs on port 7860
EXPOSE 7860

# Start FastAPI via uvicorn
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]
