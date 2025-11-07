# 🤖 Konecta ERP RAG Chatbot

AI-powered chatbot for Konecta ERP system using Retrieval-Augmented Generation (RAG).

## Features

- ✅ Document upload and processing (PDF, DOCX, TXT)
- ✅ Vector embeddings with ChromaDB
- ✅ Semantic search and retrieval
- ✅ Source citations with confidence scores
- ✅ Workflow integration (leave requests, expenses)
- ✅ Interactive web interface

## Tech Stack

- **Backend:** FastAPI, Python 3.11
- **Vector Store:** ChromaDB
- **Embeddings:** Sentence Transformers (all-MiniLM-L6-v2)
- **Frontend:** React, TailwindCSS

## Setup
```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install fastapi uvicorn chromadb sentence-transformers python-multipart pypdf python-docx python-dotenv

# Run server
python -m uvicorn app.main:app --reload
```

## Usage

1. Start the server: `python -m uvicorn app.main:app --reload`
2. Open `index.html` in browser
3. Upload documents via UI
4. Ask questions!

## API Endpoints

- `POST /chat` - Chat with the bot
- `POST /upload` - Upload documents
- `GET /documents` - List uploaded documents
- `GET /health` - Health check

## Project Structure
```
erp-chatbot/
├── app/
│   ├── main.py              # FastAPI app
│   ├── chatbot.py           # RAG chatbot
│   ├── vector_store.py      # ChromaDB manager
│   └── document_processor.py # Document processing
├── data/
│   ├── documents/           # Uploaded files
│   └── chroma_db/          # Vector store
└── index.html              # Frontend UI
```

## Author

AI Track - Konecta Internship Cycle 3