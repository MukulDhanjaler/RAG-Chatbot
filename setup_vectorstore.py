"""
setup_vectorstore.py
────────────────────
Run this ONCE after adding your PDFs to the AirIndia/ folder.
It loads all PDFs, chunks them, embeds them with Amazon Titan,
and persists them into ChromaDB at ./chroma_vectorestore.

Usage:
    python setup_vectorstore.py
"""

import os
import sys
from uuid import uuid4

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from main import embeddings, vector_store


def main():
    pdf_dir = "AirIndia"

    if not os.path.isdir(pdf_dir):
        print(f"[ERROR] Directory '{pdf_dir}' not found. Create it and add your Air India PDFs.")
        sys.exit(1)

    pdf_files = [f for f in os.listdir(pdf_dir) if f.lower().endswith(".pdf")]
    if not pdf_files:
        print(f"[ERROR] No PDF files found in '{pdf_dir}/'. Add your documents and re-run.")
        sys.exit(1)

    print(f"[INFO] Found {len(pdf_files)} PDF(s) in '{pdf_dir}/': {pdf_files}")

    print("[INFO] Loading documents...")
    loader = PyPDFDirectoryLoader(pdf_dir, glob="**/*.pdf")
    documents = loader.load()
    print(f"[INFO] Loaded {len(documents)} page(s).")

    print("[INFO] Splitting into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    texts = text_splitter.split_documents(documents)
    print(f"[INFO] Created {len(texts)} chunks.")

    print("[INFO] Embedding and storing in ChromaDB (this may take a few minutes)...")
    uuids = [str(uuid4()) for _ in range(len(texts))]
    vector_store.add_documents(documents=texts, ids=uuids)

    print("[SUCCESS] Vector store populated! You can now run the chatbot.")
    print("          Start with: uvicorn app:app --reload --port 8000")


if __name__ == "__main__":
    main()
