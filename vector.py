import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter

# === Chunk long texts ===
def chunk_documents(docs, chunk_size=1000, overlap=200):
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=overlap)
    chunks = []
    for name, text in docs:
        for chunk in splitter.split_text(text):
            chunks.append((name, chunk))
    return chunks

# === Create embeddings ===
def embed_texts(docs, model_name="all-MiniLM-L6-v2"):
    model = SentenceTransformer(model_name)
    texts = [d[1] for d in docs]
    embeddings = model.encode(texts)
    return embeddings, docs

# === Build FAISS index ===
def build_faiss_index(embeddings):
    embeddings = np.array(embeddings)
    if embeddings.size == 0:
        raise ValueError("No embeddings found.")
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)
    return index
