# ui_server.py

from fastapi import FastAPI, Request
from pydantic import BaseModel
from vector import chunk_documents, embed_texts, build_faiss_index
from loader import load_texts_from_folder
from llm import query_ollama
from logger import log_response

import numpy as np
from sentence_transformers import SentenceTransformer

app = FastAPI()

# === Request model ===
class AskRequest(BaseModel):
    question: str

# === Initialize FAISS memory on startup ===
print("🔁 Loading documents and preparing vector index...")

docs = []
for folder in ["data/pdfs", "data/emails", "data/chats"]:
    docs += load_texts_from_folder(folder)

chunks = chunk_documents(docs)
embeddings, chunk_texts = embed_texts(chunks)
index = build_faiss_index(embeddings)

# === Main API route ===
@app.post("/ask")
async def ask(request: AskRequest):
    question = request.question
    print(f"📩 Question received: {question}")

    try:
        query_embedding = SentenceTransformer("all-MiniLM-L6-v2").encode([question])
        D, I = index.search(np.array(query_embedding), k=5)
        matched_chunks = [chunk_texts[i][1] for i in I[0]]
        context = "\n\n".join(matched_chunks)
        if len(context) > 8000:
            context = context[:8000]  # truncate to avoid overloading the model
        prompt = f"Context:\n{context}\n\nQuestion:\n{question}"
        answer = query_ollama(prompt)

        log_response(question, matched_chunks, answer)
        print("✅ Final Answer:", answer)
        return {
            "question": question,
            "answer": answer,
            "matched_context": matched_chunks
        }
    except Exception as e:
        print(f"❌ Error during processing: {e}")
        return {"error": str(e)}

