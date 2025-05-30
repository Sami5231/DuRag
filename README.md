# 🧠 AI Agent for Technical Document Q&A

This is a homebrew AI assistant designed to answer questions using your personal technical documents — including PDFs, emails, and chat logs. It’s optimized for use cases like service manuals, automotive repair guides, and internal knowledge bases.

---

## 🔧 Features

- Local LLM integration via [Ollama](https://ollama.com)
- Chunked document indexing with `FAISS`
- Sentence embedding with `sentence-transformers`
- FastAPI backend with `/ask` endpoint
- Streamlit-based web UI for interactive search
- PDF image/diagram reference support (WIP)
- Dockerized for clean deployment

---

## 📁 Project Structure

ai-agent/
├── data/

│ ├── pdfs/ # Source PDFs

│ ├── emails/ # Parsed email data (MBOX/JSON)

│ └── chats/ # Chat logs

├── vector.py # Embedding + FAISS logic

├── llm.py # LLM query code

├── loader.py # Load, parse, and chunk documents

├── main.py # Entry point for CLI/terminal use

├── ui_server.py # FastAPI backend

├── ui_app.py # Streamlit UI

├── prompt.txt # LLM instruction template

├── requirements.txt

└── docker-compose.yml



---

## 🚀 Getting Started

### 1. Install dependencies

```bash
pip install -r requirements.txt
```
Make sure Ollama is running and you have a model like mistral installed.
2. Start the backend
```
python ui_server.py
```
3. Run the UI

streamlit run ui_app.py --server.port 7860

Or use Docker Compose:
```
docker compose up --build
```
📌 Notes

    Avoid checking in .venv/, data/, and other heavy files. A .gitignore is provided.

    Works well with documents like automotive repair manuals and technical guides.

    You can split large PDFs using the provided split_pdf_by_articles.py script.

📜 License

MIT — use it, share it, improve it. 🚗🤖
