"""
RAG (Retrieval-Augmented Generation) Router
Handles document uploads, vector storage, and AI-powered query responses
"""

from fastapi import APIRouter, File, UploadFile, Query, HTTPException, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import os
import json
import PyPDF2
import re

from ..services.vector_db import VectorDB
from ..services.embedding import EmbeddingService
from ..services.llm import LLMService

router = APIRouter(prefix="/api/rag", tags=["RAG"])

# Initialize services
vector_db = VectorDB()
embedding_service = EmbeddingService()

# Initialize LLM with automatic fallback
print("\n🚀 Initializing RAG services...")
try:
    llm_service = LLMService(provider="auto")
    print(f"✅ LLM Service initialized (mode: {llm_service.mode})")
except Exception as e:
    print(f"⚠️  Failed to initialize LLM service: {e}")
    print("⚠️  System will use fallback responses")

# Models
class QueryRequest(BaseModel):
    question: str
    top_k: int = 5
    include_context: bool = True

class QueryResponse(BaseModel):
    question: str
    answer: str
    context: List[dict]
    sources: List[str]
    confidence: float
    timestamp: datetime

class DocumentInfo(BaseModel):
    id: str
    filename: str
    uploaded_at: datetime
    chunks: int
    file_size: int

class DocumentsResponse(BaseModel):
    documents: List[DocumentInfo]
    total: int
    total_chunks: int


async def extract_text_from_pdf(file_content: bytes) -> str:
    """Extract text from PDF file"""
    try:
        import io
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        raise ValueError(f"Error reading PDF: {str(e)}")


async def extract_text_from_txt(file_content: bytes) -> str:
    """Extract text from text file"""
    try:
        return file_content.decode('utf-8')
    except Exception as e:
        raise ValueError(f"Error reading text file: {str(e)}")


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
    """Split text into overlapping chunks"""
    chunks = []
    for i in range(0, len(text), chunk_size - overlap):
        chunk = text[i:i + chunk_size]
        if chunk.strip():
            chunks.append(chunk)
    return chunks


@router.post("/upload", response_model=dict)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and process a document for RAG
    Supports: PDF, TXT, JSON
    """
    try:
        # Validate file type
        allowed_types = ['application/pdf', 'text/plain', 'application/json']
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"File type not supported. Allowed: {allowed_types}"
            )
        
        # Read file
        content = await file.read()
        
        # Extract text based on file type
        if file.content_type == 'application/pdf':
            text = await extract_text_from_pdf(content)
        elif file.content_type == 'text/plain':
            text = await extract_text_from_txt(content)
        elif file.content_type == 'application/json':
            text = json.dumps(json.loads(content))
        
        # Clean text
        text = re.sub(r'\s+', ' ', text).strip()
        
        if not text:
            raise HTTPException(status_code=400, detail="No text extracted from file")
        
        # Split into chunks
        chunks = chunk_text(text)
        
        # Store in vector database
        doc_id = vector_db.add_document(
            filename=file.filename,
            content=text,
            chunks=chunks,
            file_size=len(content)
        )
        
        return {
            "status": "success",
            "document_id": doc_id,
            "filename": file.filename,
            "chunks": len(chunks),
            "message": f"Document '{file.filename}' uploaded and indexed successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@router.get("/documents", response_model=DocumentsResponse)
async def list_documents():
    """List all uploaded documents"""
    try:
        documents = vector_db.list_documents()
        
        return DocumentsResponse(
            documents=documents,
            total=len(documents),
            total_chunks=sum(doc.chunks for doc in documents)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents/{doc_id}")
async def get_document(doc_id: str):
    """Get specific document details"""
    try:
        doc = vector_db.get_document(doc_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        return doc
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    """Delete a document and its embeddings"""
    try:
        success = vector_db.delete_document(doc_id)
        if not success:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return {"status": "success", "message": f"Document '{doc_id}' deleted"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    """
    Query the RAG system with a question
    Returns answer with relevant context and sources
    """
    try:
        # Validate question
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        # Get query embedding
        query_embedding = embedding_service.embed(request.question)
        
        # Search vector database for relevant chunks
        context_docs = vector_db.search(query_embedding, top_k=request.top_k)
        
        if not context_docs:
            # No relevant documents found
            return QueryResponse(
                question=request.question,
                answer="No relevant information found in the knowledge base. Please upload documents related to your question.",
                context=[],
                sources=[],
                confidence=0.0,
                timestamp=datetime.now()
            )
        
        # Prepare context for LLM
        context_text = "\n\n".join([
            f"Source: {doc['filename']}\n{doc['content']}"
            for doc in context_docs
        ])
        
        # Generate response using LLM
        if llm_service is None:
            # Fallback: Generate summary from context without LLM
            answer = f"Based on the documents provided, here's what I found:\n\n{context_text[:1000]}...\n\n⚠️ Note: Full AI analysis unavailable. Configure OpenAI API key or install Ollama for enhanced responses."
            confidence = 0.5
        else:
            try:
                answer, confidence = llm_service.generate_response(
                    question=request.question,
                    context=context_text
                )
            except Exception as e:
                print(f"❌ Error generating LLM response: {e}")
                # Fallback to context
                answer = f"Error generating AI response: {str(e)}\n\nHowever, here's the relevant context:\n\n{context_text[:1000]}..."
                confidence = 0.3
        
        # Prepare response
        context_info = [
            {
                "filename": doc['filename'],
                "content": doc['content'][:200] + "..." if len(doc['content']) > 200 else doc['content'],
                "similarity": doc.get('similarity', 0)
            }
            for doc in context_docs
        ]
        
        sources = list(set([doc['filename'] for doc in context_docs]))
        
        return QueryResponse(
            question=request.question,
            answer=answer,
            context=context_info,
            sources=sources,
            confidence=confidence,
            timestamp=datetime.now()
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@router.post("/query/ticket-search")
async def search_tickets(question: str = Query(...)):
    """
    Search tickets using semantic similarity
    Integrates with ticket system
    """
    try:
        # Get question embedding
        query_embedding = embedding_service.embed(question)
        
        # Search tickets in vector DB (if indexed)
        ticket_results = vector_db.search(query_embedding, top_k=10, collection="tickets")
        
        return {
            "question": question,
            "results": ticket_results,
            "count": len(ticket_results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/clear")
async def clear_database():
    """Clear all documents and embeddings (use with caution)"""
    try:
        vector_db.clear()
        return {"status": "success", "message": "Vector database cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_stats():
    """Get RAG system statistics"""
    try:
        stats = vector_db.get_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
