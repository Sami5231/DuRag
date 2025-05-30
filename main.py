import os
import fitz  # PyMuPDF
import requests
import numpy as np
from email import policy
from email.parser import BytesParser
import mailbox
from tqdm import tqdm
from sentence_transformers import SentenceTransformer
import faiss
from langchain.text_splitter import RecursiveCharacterTextSplitter
from loader import load_texts_from_folder # === Load and Parse Documents from Folder ===
from vector import chunk_documents, embed_texts, build_faiss_index
from llm import query_ollama
from logger import log_response


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "mistral"  # Local LLM via Ollama (e.g., mistral, llama3, gemma)


# === Main Flow ===
def main():
    docs = []

    # Load documents from all sources
    for folder in ["data/pdfs", "data/emails", "data/chats"]:
        folder_docs = load_texts_from_folder(folder)
        print(f"📁 Loaded {len(folder_docs)} from {folder}")
        docs += folder_docs

    if not docs:
        print("❌ No documents found.")
        return

    # Chunk, embed, and index
    chunks = chunk_documents(docs)
    embeddings, chunk_texts = embed_texts(chunks)
    index = build_faiss_index(np.array(embeddings))

    # Query loop
    while True:
        query = input("\n🧠 Ask something (or type 'exit'): ")
        if query.lower() == "exit":
            break

        query_embedding = SentenceTransformer("all-MiniLM-L6-v2").encode([query])
        D, I = index.search(np.array(query_embedding), k=5)

        matched_chunks = [chunk_texts[i][1] for i in I[0]]
        context = "\n\n".join(matched_chunks)

        prompt = f"Context:\n{context}\n\nQuestion:\n{query}"
        answer = query_ollama(prompt)

        print(f"\n💡 Answer:\n{answer}\n")
        log_response(query, matched_chunks, answer)


if __name__ == "__main__":
    main()
