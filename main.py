import os
from uuid import uuid4

from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_core.embeddings import Embeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_DIR = os.path.join(BASE_DIR, "AirIndia")
VECTORSTORE_DIR = os.path.join(BASE_DIR, "chroma_vectorestore")
COLLECTION_NAME = "airindia_docs"
MODEL_ID = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")


class ChromaDefaultEmbeddings(Embeddings):
    """Local ONNX MiniLM embeddings bundled with ChromaDB (no API key required)."""

    def __init__(self):
        self._ef = None

    @property
    def ef(self):
        if self._ef is None:
            self._ef = DefaultEmbeddingFunction()
        return self._ef

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        return [[float(x) for x in vec] for vec in self.ef(texts)]

    def embed_query(self, text: str) -> list[float]:
        return [float(x) for x in self.ef([text])[0]]


embeddings = ChromaDefaultEmbeddings()

vector_store = Chroma(
    collection_name=COLLECTION_NAME,
    embedding_function=embeddings,
    persist_directory=VECTORSTORE_DIR,
)


def populate_vector_store(batch_size: int = 100) -> int:
    """Load PDFs from AirIndia/ and index them into ChromaDB."""
    if not os.path.isdir(PDF_DIR):
        raise FileNotFoundError(f"PDF directory not found: {PDF_DIR}")

    loader = PyPDFDirectoryLoader(PDF_DIR, glob="**/*.pdf")
    documents = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    texts = text_splitter.split_documents(documents)

    for start in range(0, len(texts), batch_size):
        batch = texts[start : start + batch_size]
        ids = [str(uuid4()) for _ in batch]
        vector_store.add_documents(documents=batch, ids=ids)

    return len(texts)


def ensure_vector_store() -> None:
    """Populate the vector store automatically if it is empty."""
    if vector_store._collection.count() == 0:
        populate_vector_store()


def get_response(question: str, docs=None) -> str:
    """Retrieve relevant chunks and generate an answer with Google Gemini."""
    from google import genai
    from google.genai import types

    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is not set. Add it in Streamlit Secrets (free key at https://aistudio.google.com/apikey)."
        )

    ensure_vector_store()
    docs_from_vector_store = (
        docs if docs is not None else vector_store.similarity_search(question, k=3)
    )

    context_parts = []
    for doc in docs_from_vector_store:
        source_name = os.path.basename(doc.metadata.get("source", "Document"))
        page = doc.metadata.get("page")
        page_str = f", Page {int(page) + 1}" if page is not None else ""
        context_parts.append(f"[Source: {source_name}{page_str}]\n{doc.page_content}")
    context = "\n\n---\n\n".join(context_parts)

    prompt = (
        "Use the following context from official Air India documents to answer the user's question.\n"
        "If the context does not contain the answer, say so clearly.\n\n"
        f"Context:\n{context}\n\n"
        f"User's Question:\n{question}"
    )

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction="You are a helpful Air India knowledge assistant.",
            temperature=0.2,
            max_output_tokens=600,
        ),
    )
    return response.text or "I couldn't generate a response. Please try again."


if __name__ == "__main__":
    print(get_response("What is the current status of Air India?"))
