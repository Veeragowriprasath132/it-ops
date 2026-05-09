"""
Vector Database Service
Uses Chroma for local vector storage and retrieval
"""

import os
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
import uuid

try:
    import chromadb
except ImportError:
    raise ImportError("chromadb required. Install with: pip install chromadb")

from .embedding import EmbeddingService


class VectorDB:
    """Local vector database using Chroma"""
    
    def __init__(self, persist_directory: str = "./data/vector_db"):
        """
        Initialize Vector Database
        
        Args:
            persist_directory: Path to store vector embeddings
        """
        self.persist_dir = persist_directory
        os.makedirs(persist_directory, exist_ok=True)
        
        # Initialize Chroma client with persistence
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.embedding_service = EmbeddingService()
        
        # Initialize collections
        self.documents_collection = self._get_or_create_collection("documents")
        self.tickets_collection = self._get_or_create_collection("tickets")
        self.metadata_file = os.path.join(persist_directory, "metadata.json")
        self._load_metadata()
    
    def _get_or_create_collection(self, name: str):
        """Get or create a collection"""
        try:
            return self.client.get_collection(name=name)
        except:
            return self.client.create_collection(name=name)
    
    def _load_metadata(self):
        """Load metadata about documents"""
        if os.path.exists(self.metadata_file):
            with open(self.metadata_file, 'r') as f:
                self.metadata = json.load(f)
        else:
            self.metadata = {}
    
    def _save_metadata(self):
        """Save metadata about documents"""
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2, default=str)
    
    def add_document(self, filename: str, content: str, chunks: List[str], file_size: int) -> str:
        """
        Add document and its chunks to vector DB
        
        Args:
            filename: Name of the document
            content: Full document content
            chunks: List of text chunks
            file_size: Size of the file in bytes
        
        Returns:
            Document ID
        """
        doc_id = str(uuid.uuid4())
        
        # Generate embeddings for each chunk
        embeddings = []
        chunk_ids = []
        
        for i, chunk in enumerate(chunks):
            chunk_id = f"{doc_id}_chunk_{i}"
            embedding = self.embedding_service.embed(chunk)
            embeddings.append(embedding)
            chunk_ids.append(chunk_id)
        
        # Add to Chroma collection
        self.documents_collection.add(
            ids=chunk_ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=[
                {
                    "doc_id": doc_id,
                    "filename": filename,
                    "chunk_index": i,
                    "uploaded_at": datetime.now().isoformat()
                }
                for i in range(len(chunks))
            ]
        )
        
        # Store metadata
        self.metadata[doc_id] = {
            "id": doc_id,
            "filename": filename,
            "uploaded_at": datetime.now().isoformat(),
            "chunks": len(chunks),
            "file_size": file_size,
            "content_preview": content[:500]
        }
        self._save_metadata()
        
        return doc_id
    
    def search(self, query_embedding: List[float], top_k: int = 5, collection: str = "documents") -> List[Dict[str, Any]]:
        """
        Search for relevant documents using embedding
        
        Args:
            query_embedding: Embedding vector of the query
            top_k: Number of results to return
            collection: Collection to search ("documents" or "tickets")
        
        Returns:
            List of relevant documents with similarity scores
        """
        try:
            if collection == "documents":
                col = self.documents_collection
            elif collection == "tickets":
                col = self.tickets_collection
            else:
                col = self.documents_collection
            
            # Query the collection
            results = col.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    metadata = results['metadatas'][0][i] if results['metadatas'] else {}
                    distance = results['distances'][0][i] if results['distances'] else 0
                    
                    # Convert distance to similarity (1 - distance)
                    similarity = 1 - distance
                    
                    formatted_results.append({
                        "content": doc,
                        "filename": metadata.get("filename", "Unknown"),
                        "similarity": float(similarity),
                        "metadata": metadata
                    })
            
            return formatted_results
        
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    def search_by_text(self, query_text: str, top_k: int = 5, collection: str = "documents") -> List[Dict[str, Any]]:
        """
        Search using text query (convenience method)
        """
        query_embedding = self.embedding_service.embed(query_text)
        return self.search(query_embedding, top_k, collection)
    
    def list_documents(self) -> List[Dict[str, Any]]:
        """List all uploaded documents"""
        docs = []
        for doc_id, meta in self.metadata.items():
            docs.append({
                "id": doc_id,
                "filename": meta.get("filename", "Unknown"),
                "uploaded_at": meta.get("uploaded_at"),
                "chunks": meta.get("chunks", 0),
                "file_size": meta.get("file_size", 0)
            })
        return docs
    
    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Get specific document metadata"""
        if doc_id in self.metadata:
            return {
                "id": doc_id,
                "filename": self.metadata[doc_id].get("filename"),
                "uploaded_at": self.metadata[doc_id].get("uploaded_at"),
                "chunks": self.metadata[doc_id].get("chunks", 0),
                "file_size": self.metadata[doc_id].get("file_size", 0),
                "preview": self.metadata[doc_id].get("content_preview", "")
            }
        return None
    
    def delete_document(self, doc_id: str) -> bool:
        """Delete document and all its chunks"""
        try:
            if doc_id not in self.metadata:
                return False
            
            # Get all chunk IDs for this document
            collection_data = self.documents_collection.get()
            chunk_ids_to_delete = []
            
            for i, metadata in enumerate(collection_data['metadatas']):
                if metadata.get('doc_id') == doc_id:
                    chunk_ids_to_delete.append(collection_data['ids'][i])
            
            # Delete chunks
            if chunk_ids_to_delete:
                self.documents_collection.delete(ids=chunk_ids_to_delete)
            
            # Remove metadata
            del self.metadata[doc_id]
            self._save_metadata()
            
            return True
        except Exception as e:
            print(f"Delete error: {e}")
            return False
    
    def clear(self):
        """Clear all documents and embeddings"""
        try:
            self.client.delete_collection(name="documents")
            self.client.delete_collection(name="tickets")
            self.documents_collection = self._get_or_create_collection("documents")
            self.tickets_collection = self._get_or_create_collection("tickets")
            self.metadata = {}
            self._save_metadata()
        except Exception as e:
            print(f"Clear error: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        try:
            doc_count = self.documents_collection.count()
            ticket_count = self.tickets_collection.count()
            
            total_chunks = sum(meta.get('chunks', 0) for meta in self.metadata.values())
            total_size = sum(meta.get('file_size', 0) for meta in self.metadata.values())
            
            return {
                "documents": len(self.metadata),
                "total_chunks": total_chunks,
                "total_size_bytes": total_size,
                "vector_db_documents": doc_count,
                "vector_db_tickets": ticket_count,
                "storage_path": os.path.abspath(self.persist_dir)
            }
        except Exception as e:
            print(f"Stats error: {e}")
            return {}
