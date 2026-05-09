<!-- This file will serve as RAG_SETUP_GUIDE.md -->
# RAG AI Assistant - Setup & Integration Guide

## 📋 Overview

The IT Ops Dashboard now includes a complete **Retrieval-Augmented Generation (RAG)** system that enables intelligent Q&A capabilities using:

1. **Vector Database** (Chroma) - Local storage for document embeddings
2. **Embedding Model** (sentence-transformers) - Generate vector representations
3. **LLM Integration** (OpenAI/Local) - Generate intelligent responses
4. **Document Management** - Upload and index PDF, TXT, JSON files
5. **Chat Interface** - Web-based Q&A interface

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd c:\Users\2388132\Downloads\IT-p\it-ops-insights

# Install RAG dependencies
pip install -r requirements.txt
```

**Key packages installed:**
- `chromadb` - Vector database
- `sentence-transformers` - Embedding model
- `openai` - LLM API (if using GPT)
- `PyPDF2` - PDF parsing

### 2. Set Up Environment Variables

Create `.env` file with:

```env
# Existing settings
DATABASE_URL=mssql+pyodbc://SA:YourPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server

# RAG Settings
RAG_LLM_PROVIDER=openai              # or "local" for Ollama
RAG_LLM_MODEL=gpt-3.5-turbo          # or "llama2" for local
OPENAI_API_KEY=sk-your-api-key-here  # Required if provider=openai
RAG_EMBEDDING_MODEL=all-MiniLM-L6-v2 # Lightweight embedding model
RAG_VECTOR_DB_PATH=./data/vector_db  # Local storage location
```

### 3. Run the Application

```powershell
# Terminal 1: Start FastAPI backend
cd c:\Users\2388132\Downloads\IT-p\it-ops-insights
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2: Start frontend web server
cd web
python -m http.server 8080

# Terminal 3: Access dashboard
# Open browser: http://localhost:8080
```

### 4. Access RAG AI Assistant

1. Go to `http://localhost:8080`
2. Click **AI Assistant** (🤖) in sidebar
3. Upload documents or ask questions

---

## 📁 File Structure

```
app/
├── routers/
│   └── rag.py              # RAG endpoints (upload, query, list docs)
├── services/
│   ├── vector_db.py        # Chroma vector database management
│   ├── embedding.py        # Sentence-transformer embeddings
│   └── llm.py              # LLM response generation
└── main.py                 # Updated to include RAG router

web/
├── index.html              # Updated with RAG tab
├── rag.js                  # Chat interface logic
├── rag.css                 # RAG styling
├── app.js                  # Existing app logic
└── styles.css              # Existing styles

data/
└── vector_db/              # Local vector database storage
    ├── chroma.db
    └── metadata.json
```

---

## 🔌 API Endpoints

### Upload Document
```
POST /api/rag/upload
Content-Type: multipart/form-data

file: <PDF, TXT, or JSON file>

Response:
{
  "status": "success",
  "document_id": "uuid",
  "filename": "document.pdf",
  "chunks": 25,
  "message": "Document uploaded successfully"
}
```

### Query RAG System
```
POST /api/rag/query
Content-Type: application/json

{
  "question": "What are the critical issues?",
  "top_k": 5,
  "include_context": true
}

Response:
{
  "question": "What are the critical issues?",
  "answer": "Based on the knowledge base...",
  "context": [
    {
      "filename": "document.pdf",
      "content": "...",
      "similarity": 0.87
    }
  ],
  "sources": ["document.pdf"],
  "confidence": 0.92,
  "timestamp": "2024-01-20T10:30:00"
}
```

### List Documents
```
GET /api/rag/documents

Response:
{
  "documents": [
    {
      "id": "uuid",
      "filename": "document.pdf",
      "uploaded_at": "2024-01-20T10:00:00",
      "chunks": 25,
      "file_size": 102400
    }
  ],
  "total": 1,
  "total_chunks": 25
}
```

### Get Document
```
GET /api/rag/documents/{doc_id}

Response:
{
  "id": "uuid",
  "filename": "document.pdf",
  "uploaded_at": "2024-01-20T10:00:00",
  "chunks": 25,
  "file_size": 102400,
  "preview": "Document content preview..."
}
```

### Delete Document
```
DELETE /api/rag/documents/{doc_id}

Response:
{
  "status": "success",
  "message": "Document deleted"
}
```

### Search Tickets
```
GET /api/rag/query/ticket-search?question=...

Response:
{
  "question": "...",
  "results": [...],
  "count": 5
}
```

### Get Statistics
```
GET /api/rag/stats

Response:
{
  "documents": 5,
  "total_chunks": 120,
  "total_size_bytes": 512000,
  "vector_db_documents": 120,
  "vector_db_tickets": 50,
  "storage_path": "C:\\Users\\...\\data\\vector_db"
}
```

### Clear Database
```
POST /api/rag/clear

Response:
{
  "status": "success",
  "message": "Vector database cleared"
}
```

---

## 🎯 Features

### 1. Document Upload
- **Supported Formats:** PDF, TXT, JSON
- **Max File Size:** 10 MB
- **Auto-indexing:** Documents automatically split into chunks and embedded
- **Drag & Drop:** Support for drag-and-drop upload

### 2. Semantic Search
- Vector embeddings capture semantic meaning
- Find relevant information even with different wording
- Similarity scoring (0-1) indicates match quality

### 3. Smart Response Generation
- **Context-Aware:** Responses based on uploaded documents
- **Source Attribution:** Citations showing where information came from
- **Confidence Scoring:** Indicates reliability of response

### 4. Chat Interface
- Message history displayed
- Real-time typing
- Loading indicators
- Error handling

### 5. Knowledge Base Management
- View all uploaded documents
- Track chunks and file sizes
- Delete documents as needed
- Statistics dashboard

---

## ⚙️ Configuration

### Embedding Model Options

```python
# all-MiniLM-L6-v2 (default - fast, lightweight)
model_name = "all-MiniLM-L6-v2"

# all-mpnet-base-v2 (better quality, larger)
model_name = "all-mpnet-base-v2"

# multi-qa-MiniLM-L6-cos-v1 (optimized for Q&A)
model_name = "multi-qa-MiniLM-L6-cos-v1"
```

### LLM Provider Options

#### Option 1: OpenAI GPT (Recommended for Production)
```python
# In .env
RAG_LLM_PROVIDER=openai
RAG_LLM_MODEL=gpt-3.5-turbo
OPENAI_API_KEY=sk-...

# Get API key: https://platform.openai.com/api-keys
```

#### Option 2: Local LLaMA (No API costs)
```python
# In .env
RAG_LLM_PROVIDER=local
RAG_LLM_MODEL=llama2

# Install Ollama: https://ollama.ai
# Run: ollama run llama2
```

#### Option 3: HuggingFace (Free, Open Source)
```python
# Modify llm.py to use transformers library
# Add to requirements.txt: transformers>=4.30.0
```

---

## 🧪 Testing

### Test Document Upload
```bash
curl -X POST "http://localhost:8000/api/rag/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample.pdf"
```

### Test Query
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is mentioned about performance?",
    "top_k": 5
  }'
```

### Test Document List
```bash
curl "http://localhost:8000/api/rag/documents"
```

---

## 🔧 Troubleshooting

### Issue: "chromadb import error"
```bash
pip install chromadb --upgrade
```

### Issue: "sentence-transformers not found"
```bash
pip install sentence-transformers
```

### Issue: "OpenAI API key not set"
```env
# Add to .env
OPENAI_API_KEY=sk-your-actual-key
```

### Issue: Vector DB taking too long to initialize
- First load downloads embedding model (~500MB)
- Subsequent loads are cached locally
- To clear cache: delete `~/.cache/huggingface/`

### Issue: Documents not searchable
1. Check if chunks were created (view stats)
2. Verify embeddings were generated
3. Try deleting and re-uploading document

### Issue: Slow query responses
- Using heavy embedding model: switch to `all-MiniLM-L6-v2`
- Large number of chunks: reduce chunk size in `rag.py`
- LLM timeout: increase timeout in `llm.py`

---

## 📈 Performance Optimization

### 1. Chunk Size
```python
# In rag.py
chunk_size = 500     # Characters per chunk
overlap = 100        # Overlap between chunks

# Smaller chunks = faster search, less context
# Larger chunks = more context, slower search
```

### 2. Search Results
```python
# In rag.py
top_k = 5  # Number of results returned
# Reduce for speed, increase for better context
```

### 3. Embedding Model
```python
# Lightweight: all-MiniLM-L6-v2 (fastest)
# Medium: multi-qa-MiniLM-L6-cos-v1
# Heavy: all-mpnet-base-v2 (most accurate)
```

---

## 🔐 Security Considerations

1. **API Key Protection**
   - Never commit `.env` with real keys
   - Use environment variables
   - Rotate keys regularly

2. **File Upload Validation**
   - Only PDF, TXT, JSON allowed
   - Max 10MB file size
   - Scan uploaded files

3. **Rate Limiting** (implement in production)
   - Limit queries per user
   - Implement authentication
   - Monitor API usage

4. **Data Privacy**
   - Vector DB stored locally
   - No data sent to external services (except OpenAI if configured)
   - Implement encryption for sensitive data

---

## 📚 Example Use Cases

### 1. IT Infrastructure Documentation Q&A
- Upload network diagrams, runbooks
- Query: "How do I recover from database failure?"

### 2. Incident Analysis
- Upload incident reports, logs
- Query: "What caused the outage on 2024-01-15?"

### 3. Ticket Context Search
- Integrate with ticket system
- Query: "Show me similar issues"

### 4. Knowledge Base Search
- Upload procedures, policies
- Query: "What is the backup procedure?"

### 5. Performance Analysis
- Upload metrics, reports
- Query: "What caused the performance spike?"

---

## 🚦 Next Steps

1. ✅ Install dependencies
2. ✅ Configure environment
3. ✅ Start backend and frontend
4. ✅ Upload sample documents
5. ✅ Test queries
6. ✅ Integrate with ticket system
7. ✅ Scale to production

---

## 📞 Support

For issues or questions:
1. Check troubleshooting section
2. Review API documentation
3. Check backend logs
4. Verify configuration
5. Test individual endpoints

---

## 🎓 Learning Resources

- Vector Databases: https://www.pinecone.io/learn/vector-database/
- Embeddings: https://platform.openai.com/docs/guides/embeddings
- RAG Pattern: https://www.pinecone.io/learn/retrieval-augmented-generation/
- Sentence Transformers: https://www.sbert.net/
- Chroma Docs: https://docs.trychroma.com/

---

**Last Updated:** 2024-01-20
**Version:** 1.0
**Status:** Production Ready
