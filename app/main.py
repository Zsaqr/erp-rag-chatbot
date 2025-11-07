from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
from app.chatbot import chatbot
from app.document_processor import processor
from app.document_ai import document_ai

app = FastAPI(
    title="Konecta ERP Chatbot",
    description="RAG-powered ERP Assistant",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    question: str
    conversation_id: Optional[str] = "default"

@app.get("/")
async def root():
    return {
        "message": "Konecta ERP Chatbot API",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/chat")
async def chat(request: ChatRequest):
    """Main chat endpoint"""
    try:
        response = chatbot.chat(request.question)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload a document and add to vector store"""
    try:
        # Check file extension
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ['.pdf', '.docx', '.txt']:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format. Supported: PDF, DOCX, TXT"
            )
        
        # Save file
        upload_dir = "data/documents"
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, file.filename)
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Process document
        text = processor.load_document(file_path)
        chunks = processor.chunk_text(text)
        
        # Add to vector store
        from app.vector_store import vector_store
        
        metadatas = [
            {
                "source": file.filename,
                "chunk_id": i,
                "total_chunks": len(chunks)
            }
            for i in range(len(chunks))
        ]
        
        vector_store.add_documents(chunks, metadatas, file.filename)
        
        return {
            "status": "success",
            "filename": file.filename,
            "file_path": file_path,
            "text_length": len(text),
            "chunks_created": len(chunks),
            "message": f"Document uploaded, processed, and added to vector store successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/process-document")
async def process_document_ai(file: UploadFile = File(...)):
    """Process document with AI extraction"""
    try:
        # Check file extension
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ['.pdf', '.docx', '.txt']:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format. Supported: PDF, DOCX, TXT"
            )
        
        # Save file
        upload_dir = "data/documents"
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, file.filename)
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Read document
        text = processor.load_document(file_path)
        
        # AI Processing
        doc_type = document_ai.detect_document_type(text)
        extracted_data = document_ai.process_document(text, doc_type)
        validation = document_ai.validate_document(extracted_data)
        
        # Add to vector store
        chunks = processor.chunk_text(text)
        from app.vector_store import vector_store
        
        metadatas = [
            {
                "source": file.filename,
                "chunk_id": i,
                "doc_type": doc_type
            }
            for i in range(len(chunks))
        ]
        vector_store.add_documents(chunks, metadatas, file.filename)
        
        return {
            "status": "success",
            "filename": file.filename,
            "document_type": doc_type,
            "extracted_data": extracted_data,
            "validation": validation,
            "chunks_created": len(chunks),
            "message": f"Document processed with AI. Type detected: {doc_type}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents")
async def list_documents():
    """List all uploaded documents"""
    doc_dir = "data/documents"
    
    if not os.path.exists(doc_dir):
        return {"documents": [], "total": 0}
    
    documents = []
    for filename in os.listdir(doc_dir):
        file_path = os.path.join(doc_dir, filename)
        if os.path.isfile(file_path):
            documents.append({
                "filename": filename,
                "size_kb": round(os.path.getsize(file_path) / 1024, 2)
            })
    
    return {
        "documents": documents,
        "total": len(documents)
    }