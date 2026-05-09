"""
Embedding Service
Generates vector embeddings for text using sentence-transformers with fallback
"""

from typing import List, Union
import numpy as np
import hashlib

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False


class EmbeddingService:
    """Service for generating text embeddings with fallback support"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize Embedding Service with automatic fallback
        
        Args:
            model_name: HuggingFace model to use for embeddings
                Default: all-MiniLM-L6-v2 (lightweight, ~22MB)
        """
        self.model_name = model_name
        self.model = None
        self.mode = "fallback"
        
        # Try to initialize sentence-transformers
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                import ssl
                # Disable SSL verification for model downloads (workaround for corporate networks)
                ssl._create_default_https_context = ssl._create_unverified_context
                
                self.model = SentenceTransformer(model_name, trust_remote_code=True)
                self.mode = "transformers"
                print(f"✓ SentenceTransformer loaded: {model_name}")
            except Exception as e:
                print(f"⚠ Failed to load SentenceTransformer: {e}")
                print("  Using fallback embedding mode")
                self.mode = "fallback"
        else:
            print("⚠ sentence-transformers not available, using fallback mode")
            self.mode = "fallback"
    
    def embed(self, text: Union[str, List[str]], convert_to_numpy: bool = True) -> Union[List[float], np.ndarray]:
        """
        Generate embedding for text
        
        Args:
            text: Single text or list of texts to embed
            convert_to_numpy: Convert to numpy array
        
        Returns:
            Embedding vector(s) - 384-dim for transformers, simple hash-based for fallback
        """
        if self.mode == "transformers":
            return self._embed_transformers(text, convert_to_numpy)
        else:
            return self._embed_fallback(text, convert_to_numpy)
    
    def _embed_transformers(self, text: Union[str, List[str]], convert_to_numpy: bool) -> Union[List[float], np.ndarray]:
        """Generate embeddings using sentence-transformers"""
        try:
            if isinstance(text, str):
                embedding = self.model.encode(text, convert_to_numpy=False)
                return embedding.tolist()
            else:
                embeddings = self.model.encode(text, convert_to_numpy=convert_to_numpy)
                if convert_to_numpy:
                    return embeddings
                else:
                    return [e.tolist() for e in embeddings]
        except Exception as e:
            print(f"Transformer embedding failed: {e}, falling back")
            return self._embed_fallback(text, convert_to_numpy)
    
    def _embed_fallback(self, text: Union[str, List[str]], convert_to_numpy: bool) -> Union[List[float], np.ndarray]:
        """Fallback embedding using simple hashing"""
        # Use consistent hashing to generate 384-dim embeddings (matching SentenceTransformer)
        embedding_dim = 384
        
        if isinstance(text, str):
            # Generate deterministic embedding from text hash
            embedding = self._hash_to_embedding(text, embedding_dim)
            if convert_to_numpy:
                return np.array(embedding)
            else:
                return embedding
        else:
            # Multiple texts
            embeddings = [self._hash_to_embedding(t, embedding_dim) for t in text]
            if convert_to_numpy:
                return np.array(embeddings)
            else:
                return embeddings
    
    def _hash_to_embedding(self, text: str, dim: int = 384) -> List[float]:
        """Convert text hash to embedding vector"""
        # Use multiple hash passes to create a pseudo-random but deterministic embedding
        embedding = []
        for i in range(dim):
            # Create unique hash for each dimension
            hash_input = f"{text}_{i}".encode('utf-8')
            hash_value = int(hashlib.md5(hash_input).hexdigest(), 16)
            # Normalize to [-1, 1] range
            normalized_value = 2 * ((hash_value % 1000) / 1000.0) - 1
            embedding.append(normalized_value)
        
        # Normalize embedding to unit vector
        arr = np.array(embedding)
        norm = np.linalg.norm(arr)
        if norm > 0:
            arr = arr / norm
        return arr.tolist()
    
    def similarity(self, text1: str, text2: str) -> float:
        """
        Calculate cosine similarity between two texts
        
        Args:
            text1: First text
            text2: Second text
        
        Returns:
            Similarity score (0-1)
        """
        try:
            embeddings = self.embed([text1, text2], convert_to_numpy=True)
            # Calculate cosine similarity
            e1 = embeddings[0]
            e2 = embeddings[1]
            
            # Dot product
            dot_product = np.dot(e1, e2)
            # Normalize by norms (should already be unit vectors but just in case)
            norm1 = np.linalg.norm(e1)
            norm2 = np.linalg.norm(e2)
            
            if norm1 > 0 and norm2 > 0:
                similarity = dot_product / (norm1 * norm2)
            else:
                similarity = 0.0
            
            return float(max(0.0, min(1.0, similarity)))  # Clamp to [0, 1]
        except Exception as e:
            print(f"Similarity calculation error: {e}")
            return 0.0
    
    def get_embedding_dimension(self) -> int:
        """Get dimension of embeddings"""
        return 384  # Standard dimension for both transformers and fallback
