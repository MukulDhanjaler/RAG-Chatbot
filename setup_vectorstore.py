"""
setup_vectorstore.py
────────────────────
Run this ONCE after adding or changing PDFs in the AirIndia/ folder.
It loads all PDFs, chunks them, embeds them with ChromaDB's local ONNX
MiniLM model (no API key needed), and persists them at ./chroma_vectorestore.

Usage:
    python setup_vectorstore.py
"""

import os
import shutil
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_DIR = os.path.join(BASE_DIR, "AirIndia")
VECTORSTORE_DIR = os.path.join(BASE_DIR, "chroma_vectorestore")


def main():
    if not os.path.isdir(PDF_DIR):
        print(f"[ERROR] Directory '{PDF_DIR}' not found. Create it and add your Air India PDFs.")
        sys.exit(1)

    pdf_files = [f for f in os.listdir(PDF_DIR) if f.lower().endswith(".pdf")]
    if not pdf_files:
        print(f"[ERROR] No PDF files found in '{PDF_DIR}/'. Add your documents and re-run.")
        sys.exit(1)

    print(f"[INFO] Found {len(pdf_files)} PDF(s) in '{PDF_DIR}/': {pdf_files}")
    if os.path.isdir(VECTORSTORE_DIR):
        print("[INFO] Removing old vector store before re-indexing...")
        shutil.rmtree(VECTORSTORE_DIR)

    print("[INFO] Loading, chunking, and embedding documents into ChromaDB...")
    from main import populate_vector_store
    chunk_count = populate_vector_store()

    print(f"[SUCCESS] Vector store populated with {chunk_count} chunks!")
    print("          Start the app with: streamlit run app.py")


if __name__ == "__main__":
    main()
