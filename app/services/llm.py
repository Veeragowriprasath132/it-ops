"""
LLM Service
Handles response generation using OpenAI or local LLM with intelligent fallbacks
"""

from typing import Tuple, Optional
import os


class LLMService:
    """Service for generating responses using LLM"""
    
    def __init__(self, provider: str = "auto", model: Optional[str] = None):
        """
        Initialize LLM Service with automatic fallback support
        
        Args:
            provider: "openai", "local", or "auto" (default)
            model: Model name (e.g., "gpt-3.5-turbo", "llama2")
        """
        self.provider = provider
        self.client = None
        self.model = model
        self.mode = "fallback"  # Default to fallback
        
        # Try to auto-detect available LLM
        if provider == "auto":
            if self._try_init_openai():
                self.provider = "openai"
                self.mode = "openai"
            elif self._try_init_local():
                self.provider = "local"
                self.mode = "local"
            else:
                print("⚠ No LLM providers available, using fallback mode")
                self.mode = "fallback"
        
        elif provider == "openai":
            if self._try_init_openai():
                self.mode = "openai"
            else:
                print("⚠ OpenAI unavailable, falling back to basic mode")
                self.mode = "fallback"
        
        elif provider == "local":
            if self._try_init_local():
                self.mode = "local"
            else:
                print("⚠ Local LLM unavailable, falling back to basic mode")
                self.mode = "fallback"
    
    def _try_init_openai(self) -> bool:
        """Try to initialize OpenAI client"""
        try:
            from openai import OpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                return False
            self.client = OpenAI(api_key=api_key)
            self.model = self.model or "gpt-3.5-turbo"
            print(f"✓ OpenAI initialized with model: {self.model}")
            return True
        except Exception as e:
            print(f"✗ OpenAI init failed: {e}")
            return False
    
    def _try_init_local(self) -> bool:
        """Try to initialize local Ollama"""
        try:
            import ollama
            self.model = self.model or "llama2"
            # Test connection
            ollama.list()
            print(f"✓ Ollama initialized with model: {self.model}")
            return True
        except Exception as e:
            print(f"✗ Ollama init failed: {e}")
            return False
    
    def generate_response(self, question: str, context: str, max_tokens: int = 500) -> Tuple[str, float]:
        """
        Generate response based on question and context
        
        Args:
            question: User question
            context: Retrieved context from vector DB
            max_tokens: Maximum tokens in response
            
        Returns:
            Tuple of (response, confidence_score)
        """
        if self.mode == "openai":
            return self._generate_with_openai(question, context, max_tokens)
        elif self.mode == "local":
            return self._generate_with_ollama(question, context, max_tokens)
        else:
            return self._generate_fallback(question, context)
    
    def _generate_with_openai(self, question: str, context: str, max_tokens: int) -> Tuple[str, float]:
        """Generate response using OpenAI API"""
        try:
            if not self.client:
                return self._generate_fallback(question, context)
            
            system_prompt = """You are an intelligent IT Operations Assistant. Your role is to:
1. Answer questions based on the provided context
2. Be concise and specific in your responses
3. If the context doesn't contain relevant information, say so clearly
4. Always cite the source documents when applicable
5. Provide actionable insights for IT operations teams"""
            
            user_prompt = f"""Context from knowledge base:
{context}

User Question: {question}

Please provide a helpful response based on the context above."""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.7,
            )
            
            answer = response.choices[0].message.content
            confidence = 0.9  # High confidence for OpenAI
            
            return answer, confidence
        
        except Exception as e:
            print(f"OpenAI error: {e}")
            return self._generate_fallback(question, context)
    
    def _generate_with_ollama(self, question: str, context: str, max_tokens: int) -> Tuple[str, float]:
        """Generate response using local Ollama"""
        try:
            import ollama
            
            system_prompt = """You are an intelligent IT Operations Assistant. Your role is to:
1. Answer questions based on the provided context
2. Be concise and specific in your responses
3. If the context doesn't contain relevant information, say so clearly
4. Always cite the source documents when applicable
5. Provide actionable insights for IT operations teams"""
            
            prompt = f"""{system_prompt}

Context from knowledge base:
{context}

User Question: {question}

Response:"""
            
            response = ollama.generate(
                model=self.model,
                prompt=prompt,
                stream=False,
            )
            
            answer = response.get("response", "Unable to generate response").strip()
            confidence = 0.85  # Slightly lower for local models
            
            return answer, confidence
        
        except Exception as e:
            print(f"Ollama error: {e}")
            return self._generate_fallback(question, context)
    
    def _generate_fallback(self, question: str, context: str) -> Tuple[str, float]:
        """
        Fallback response generator - works without any LLM
        Uses simple extraction and formatting
        """
        # Extract first meaningful sentences from context
        sentences = [s.strip() for s in context.split(".") if s.strip()]
        
        if sentences:
            # Build response from context
            answer = "Based on the provided documentation: "
            answer += sentences[0] + ". "
            if len(sentences) > 1:
                answer += sentences[1]
            confidence = 0.6
        else:
            answer = f"Unable to find specific information about '{question}' in the documentation."
            confidence = 0.2
        
        return answer, confidence
    
    def extract_keywords(self, text: str) -> list:
        """Extract keywords from text"""
        try:
            if self.mode == "openai" and self.client:
                return self._extract_keywords_openai(text)
            elif self.mode == "local":
                return self._extract_keywords_local(text)
            else:
                return self._extract_keywords_fallback(text)
        except Exception as e:
            print(f"Error extracting keywords: {e}")
            return []
    
    def _extract_keywords_openai(self, text: str) -> list:
        """Extract keywords using OpenAI"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{
                    "role": "user",
                    "content": f"Extract 3-5 key technical terms from this text. Return only keywords, comma-separated.\n\nText: {text}"
                }],
                max_tokens=50,
                temperature=0.5,
            )
            keywords_text = response.choices[0].message.content
            keywords = [kw.strip() for kw in keywords_text.split(",")]
            return keywords
        except Exception as e:
            print(f"Error extracting keywords with OpenAI: {e}")
            return []
    
    def _extract_keywords_local(self, text: str) -> list:
        """Extract keywords using Ollama"""
        try:
            import ollama
            response = ollama.generate(
                model=self.model,
                prompt=f"Extract 3-5 key technical terms from this text. Return only keywords, comma-separated.\n\nText: {text}",
                stream=False,
            )
            keywords_text = response.get("response", "")
            keywords = [kw.strip() for kw in keywords_text.split(",")]
            return keywords
        except Exception as e:
            print(f"Error extracting keywords with Ollama: {e}")
            return []
    
    def _extract_keywords_fallback(self, text: str) -> list:
        """Extract keywords using simple fallback"""
        # Split by common technical separators
        words = text.lower().split()
        # Filter common words and get unique terms
        common_words = {"the", "a", "an", "and", "or", "is", "it", "in", "to", "for", "of", "with", "on", "at"}
        keywords = list(set([w for w in words if w not in common_words and len(w) > 3]))[:5]
        return keywords
    
    def summarize(self, text: str, max_length: int = 100) -> str:
        """Summarize text"""
        try:
            if self.mode == "openai" and self.client:
                return self._summarize_openai(text, max_length)
            elif self.mode == "local":
                return self._summarize_local(text, max_length)
            else:
                return self._summarize_fallback(text, max_length)
        except Exception as e:
            print(f"Error summarizing: {e}")
            return text[:max_length]
    
    def _summarize_openai(self, text: str, max_length: int) -> str:
        """Summarize using OpenAI"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{
                    "role": "user",
                    "content": f"Summarize this text in {max_length} words or less:\n\n{text}"
                }],
                max_tokens=max_length,
                temperature=0.5,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error summarizing with OpenAI: {e}")
            return text[:max_length]
    
    def _summarize_local(self, text: str, max_length: int) -> str:
        """Summarize using Ollama"""
        try:
            import ollama
            response = ollama.generate(
                model=self.model,
                prompt=f"Summarize this text in {max_length} words or less:\n\n{text}",
                stream=False,
            )
            return response.get("response", text[:max_length]).strip()
        except Exception as e:
            print(f"Error summarizing with Ollama: {e}")
            return text[:max_length]
    
    def _summarize_fallback(self, text: str, max_length: int) -> str:
        """Simple fallback summarization"""
        words = text.split()
        summary_words = words[:len(words)//3]  # Take first third
        summary = " ".join(summary_words)
        if len(summary) > max_length:
            summary = summary[:max_length].rsplit(" ", 1)[0] + "..."
        return summary
