# ✈️ Air India RAG Chatbot

A **Retrieval-Augmented Generation (RAG)** chatbot built around Air India documents, powered by **Amazon Bedrock (Nova Pro)** and **ChromaDB**.

---

## 🏗️ Architecture

```
Browser → FastAPI (app.py) → main.py (RAG)
                                ├── ChromaDB (vector store)
                                ├── Amazon Titan Embeddings (Bedrock)
                                └── Amazon Nova Pro LLM (Bedrock)
```

---

## ⚙️ Setup

### 1. Clone & install dependencies

```bash
git clone https://github.com/MukulDhanjaler/RAG-Chatbot.git
cd RAG-Chatbot
pip install -r requirements.txt
```

### 2. Configure AWS credentials

```bash
cp .env.example .env
# Edit .env and add your real AWS keys
```

Or use the AWS CLI:
```bash
aws configure
```

Ensure your IAM user has access to **Amazon Bedrock** in region `eu-west-3` with the models:
- `amazon.titan-embed-text-v2:0` (embeddings)
- `eu.amazon.nova-pro-v1:0` (LLM)

### 3. Add your Air India PDFs

Place all PDF documents inside the `AirIndia/` folder:

```bash
cp your_documents/*.pdf AirIndia/
```

### 4. Populate the vector store (run ONCE)

```bash
python setup_vectorstore.py
```

This loads all PDFs, chunks them, embeds them with Amazon Titan, and saves them to ChromaDB.

### 5. Run the server

```bash
uvicorn app:app --reload --port 8000
```

Open **http://localhost:8000** in your browser.

---

## 🗂️ Project Structure

```
RAG-Chatbot/
├── app.py                  # FastAPI server (replaces Streamlit)
├── main.py                 # RAG core: embeddings + LLM + get_response()
├── setup_vectorstore.py    # One-time PDF ingestion script
├── requirements.txt        # Python dependencies
├── .env.example            # AWS credential template
├── static/
│   └── index.html          # Premium Air India chat UI
├── AirIndia/               # ← Put your PDF documents here
└── chroma_vectorestore/    # ChromaDB persistence (auto-created)
```

---

## 🔌 API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Serves the chat UI |
| `GET` | `/health` | Backend health check |
| `POST` | `/chat` | Ask a question |

### Example

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "What are Air India baggage allowance rules?"}'
```

```json
{
  "answer": "Air India allows...",
  "sources": [
    {
      "content": "Passengers travelling on domestic routes...",
      "page": 4,
      "source": "AirIndia/baggage_policy.pdf"
    }
  ]
}
```
