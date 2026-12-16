# ✈️ Air India RAG Chatbot

A **Retrieval-Augmented Generation (RAG)** chatbot built around Air India documents, powered by **Google Gemini 3.5 Flash-Lite** and **ChromaDB** (with local ONNX embeddings).

---

## 🏗️ Architecture

```
Browser → Streamlit (app.py) → main.py (RAG)
                                  ├── ChromaDB (local ONNX MiniLM embeddings)
                                  └── Google Gemini 3.5 Flash-Lite (generation)
```

---

## ⚙️ Setup

### 1. Clone & install dependencies

```bash
git clone https://github.com/MukulDhanjaler/RAG-Chatbot.git
cd RAG-Chatbot
pip install -r requirements.txt
```

### 2. Configure your Gemini API key

Get a free API key from **Google AI Studio**: https://aistudio.google.com/apikey

For local development:
```bash
cp .env.example .env
# Edit .env and add GEMINI_API_KEY
```

For **Streamlit Community Cloud**:
Go to **App Settings → Secrets** and add:
```toml
GEMINI_API_KEY = "your_gemini_api_key_here"
```

### 3. (Optional) Rebuild the vector store

A pre-indexed `chroma_vectorestore/` is included. If you add or update PDFs in `AirIndia/`, run:

```bash
python setup_vectorstore.py
```

### 4. Run locally

```bash
streamlit run app.py
```

---

## 🗂️ Project Structure

```
RAG-Chatbot/
├── app.py                     # Streamlit chat UI
├── main.py                    # RAG core: ChromaDB retrieval + Gemini generation
├── setup_vectorstore.py       # PDF ingestion script
├── requirements.txt           # Python dependencies
├── .streamlit/
│   ├── config.toml            # Streamlit theme
│   └── secrets.toml.example   # Streamlit Secrets template
├── AirIndia/                  # Source PDF documents
└── chroma_vectorestore/       # ChromaDB persistence
```
