from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import json
import os

# ─────────────────────────────────────────────
# Load .env if present (local dev)
# ─────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

PORT = int(os.environ.get("PORT", 8000))

# ─────────────────────────────────────────────
# Import the RAG core
# ─────────────────────────────────────────────
from main import get_response, vector_store

app = FastAPI(title="Air India RAG Chatbot API", version="1.0.0")

# ─────────────────────────────────────────────
# Serve the static frontend
# ─────────────────────────────────────────────
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", response_class=FileResponse)
async def serve_frontend():
    return FileResponse("static/index.html")


# ─────────────────────────────────────────────
# Health check
# ─────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok", "model": "eu.amazon.nova-pro-v1:0"}


# ─────────────────────────────────────────────
# Chat endpoint
# ─────────────────────────────────────────────
class ChatRequest(BaseModel):
    question: str


class Source(BaseModel):
    content: str
    page: int | None = None
    source: str | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        # Retrieve relevant docs from vector store for source display
        docs = vector_store.similarity_search(question, k=3)
        sources = []
        for doc in docs:
            meta = doc.metadata or {}
            sources.append(Source(
                content=doc.page_content[:300],
                page=meta.get("page"),
                source=meta.get("source", "Air India Document"),
            ))

        # Get the LLM response
        result = get_response(question)
        answer = result["output"]["message"]["content"][0]["text"]

        return ChatResponse(answer=answer, sources=sources)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
