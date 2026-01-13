"""
WAY RAG Engine Core Implementation
Handles retrieval-augmented generation with vector search
"""

import asyncio
import logging
import time
from typing import List, Optional, Tuple
from datetime import datetime
import os

# ✅ FORCE LOAD .env IMMEDIATELY
from dotenv import load_dotenv
load_dotenv(override=True)

from models import (
    QueryRequest,
    QueryResponse,
    SourceDocument,
    DocumentChunk,
    VectorSearchRequest,
    VectorSearchResult,
    BusinessSignals,
    DebugInfo,
    LatencyBreakdown
)
from business_signals import BusinessSignalsDetector
import google.generativeai as genai

logger = logging.getLogger(__name__)


class WAYRAGEngine:
    """
    WAY RAG Engine - Main retrieval-augmented generation engine
    Handles vector search, document retrieval, and response generation
    """
    
    def __init__(self):
        """Initialize the RAG engine"""
        self.vector_db = None
        self.llm_model = None
        self.embeddings_model = None
        self.documents_cache: dict[str, DocumentChunk] = {}
        self.initialized = False
        
        # Configuration
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.qdrant_url = os.getenv("QDRANT_URL", "http://localhost:6333")
        # ✅ FIX: Load model from env or use gemini-1.5-flash as default (Replaces hardcoded gemini-pro)
        self.gemini_model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self.embedding_model = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        self.confidence_threshold = 0.6
    
    async def initialize(self) -> None:
        """Initialize RAG engine components"""
        try:
            logger.info("Initializing RAG engine components...")
            
            # Initialize embeddings model
            await self._init_embeddings_model()
            
            # Initialize vector database
            await self._init_vector_db()
            
            # Initialize LLM client
            await self._init_llm_client()
            
            self.initialized = True
            logger.info("RAG engine initialization completed successfully")
        
        except Exception as e:
            logger.error(f"Failed to initialize RAG engine: {str(e)}", exc_info=True)
            raise
    
    async def _init_embeddings_model(self) -> None:
        """Initialize SentenceTransformers embedding model"""
        try:
            from sentence_transformers import SentenceTransformer
            logger.info(f"Loading embedding model: {self.embedding_model}")
            self.embeddings_model = SentenceTransformer(self.embedding_model)
            logger.info("Embedding model loaded successfully")
        except ImportError:
            logger.warning("SentenceTransformers not installed. Install with: pip install sentence-transformers")
            raise
    
    async def _init_vector_db(self) -> None:
        """Initialize Qdrant vector database connection"""
        try:
            from qdrant_client import QdrantClient
            logger.info(f"Connecting to Qdrant at {self.qdrant_url}")
            self.vector_db = QdrantClient(url=self.qdrant_url)
            logger.info("Vector database connected successfully")
        except ImportError:
            logger.warning("Qdrant client not installed. Install with: pip install qdrant-client")
            raise
    
    async def _init_llm_client(self) -> None:
        """Initialize Gemini LLM client"""
        try:
            # Re-read from environment (in case it was just loaded)
            self.api_key = os.getenv("GEMINI_API_KEY")
            # ✅ FIX: Re-read model name from env
            self.gemini_model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
            
            # Debug output
            if not self.api_key:
                print(f"\n❌ GEMINI_API_KEY not found!")
                print(f"   Current directory: {os.getcwd()}")
                print(f"   .env exists: {os.path.exists('.env')}")
                all_vars = {k: v[:20]+'...' if len(v)>20 else v for k, v in os.environ.items() if 'GEMINI' in k}
                print(f"   GEMINI vars: {all_vars}")
                raise ValueError("GEMINI_API_KEY environment variable not set")
            
            # Success
            print(f"\n✅ GEMINI_API_KEY loaded: {self.api_key[:15]}...")
            print(f"✅ Using Gemini Model: {self.gemini_model_name}")
            logger.info(f"Initializing Gemini client with model: {self.gemini_model_name}")
            
            genai.configure(api_key=self.api_key)
            # ✅ FIX: Use dynamic model name instead of hardcoded "gemini-pro"
            self.llm_model = genai.GenerativeModel(self.gemini_model_name)
            logger.info("Gemini client initialized successfully")
        except ImportError:
            logger.warning("google-generativeai not installed. Install with: pip install google-generativeai")
            raise
    
    async def process_query(self, request: QueryRequest) -> QueryResponse:
        """
        Process a query using RAG pipeline (Brief v2.0 compliant)
        
        Args:
            request: QueryRequest containing the user query and trace_id
            
        Returns:
            QueryResponse with generated answer, rag_confidence, and business signals
        """
        start_time = time.time()
        search_start = time.time()
        
        try:
            logger.info(f"[{request.trace_id}] Processing query: {request.query}")
            
            # Step 1: Generate embedding for the query
            query_vector = await self._embed_text(request.query)
            
            # Step 2: Retrieve relevant documents from vector database
            relevant_docs = await self._retrieve_documents(
                query_vector,
                top_k=request.max_results
            )
            search_ms = (time.time() - search_start) * 1000
            
            # Step 3: Prepare context from retrieved documents
            context = self._prepare_context(request.query, relevant_docs)
            
            # Step 4: Generate response using LLM
            llm_start = time.time()
            answer, answer_confidence = await self._generate_response(
                request.query,
                context,
                temperature=request.temperature
            )
            llm_ms = (time.time() - llm_start) * 1000
            
            # Step 5: Calculate RAG confidence (Brief v2.0 formula)
            top_doc_score = max([score for _, score in relevant_docs], default=0.0)
            num_relevant_docs = len(relevant_docs)
            rag_confidence = self._calculate_rag_confidence(top_doc_score, num_relevant_docs)
            
            # Step 6: Detect business signals
            business_signals = BusinessSignalsDetector.detect(request.query, request.user_dept)
            
            # Step 7: Determine suggested action
            suggested_action = "escalate" if rag_confidence < 0.70 else "answer"
            
            # Step 8: Format source documents
            retrieved_docs = self._format_sources(relevant_docs)
            
            # Step 9: Get document IDs for citations
            citations = [doc.doc_id for doc in retrieved_docs]
            
            # Calculate latency
            total_ms = (time.time() - start_time) * 1000
            latency_breakdown = LatencyBreakdown(
                search_ms=search_ms,
                llm_ms=llm_ms,
                total_ms=total_ms
            )
            
            # Create debug info
            debug_info = DebugInfo(
                top_doc_score=top_doc_score,
                num_relevant_docs=num_relevant_docs,
                latency_breakdown=latency_breakdown,
                trace_id=request.trace_id
            )
            
            # Create response with v2.0 schema
            response = QueryResponse(
                query=request.query,
                answer=answer,
                rag_confidence=rag_confidence,
                suggested_action=suggested_action,
                business_signals=BusinessSignals(**business_signals),
                citations=citations,
                retrieved_docs=retrieved_docs,
                debug_info=debug_info,
                timestamp=datetime.utcnow()
            )
            
            logger.info(f"[{request.trace_id}] Query processed. Confidence: {rag_confidence:.2f}, Action: {suggested_action}")
            return response
        
        except Exception as e:
            logger.error(f"[{request.trace_id}] Error processing query: {str(e)}", exc_info=True)
            # Return error response with minimal fields
            return self._create_error_response(request, str(e))
    
    async def _embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for text
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        try:
            embedding = self.embeddings_model.encode(text, convert_to_tensor=False)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}", exc_info=True)
            raise
    
    async def _retrieve_documents(
        self,
        query_vector: List[float],
        top_k: int = 5
    ) -> List[Tuple[DocumentChunk, float]]:
        """
        Retrieve relevant documents from vector database
        
        Args:
            query_vector: Query embedding vector
            top_k: Number of top results to retrieve
            
        Returns:
            List of tuples (DocumentChunk, similarity_score)
        """
        try:
            # Mock implementation - in production, this would query Qdrant
            # For now, return empty list to demonstrate the structure
            logger.info(f"Retrieving top {top_k} documents from vector database")
            
            # This would be replaced with actual Qdrant search:
            # results = self.vector_db.search(...)
            
            return []
        except Exception as e:
            logger.error(f"Error retrieving documents: {str(e)}", exc_info=True)
            return []
    
    def _prepare_context(
        self,
        query: str,
        relevant_docs: List[Tuple[DocumentChunk, float]]
    ) -> str:
        """
        Prepare context string from retrieved documents
        
        Args:
            query: Original query
            relevant_docs: Retrieved documents with scores
            
        Returns:
            Formatted context string
        """
        if not relevant_docs:
            return "No relevant documents found."
        
        context_parts = ["Retrieved context:"]
        for doc, score in relevant_docs:
            context_parts.append(f"\n[Score: {score:.2f}] {doc.content}")
        
        return "\n".join(context_parts)
    
    async def _generate_response(
        self,
        query: str,
        context: str,
        temperature: float = 0.7
    ) -> Tuple[str, float]:
        """
        Generate response using Gemini LLM with RAG context
        
        Args:
            query: User query
            context: Retrieved context
            temperature: LLM temperature parameter
            
        Returns:
            Tuple of (generated_answer, confidence_score)
        """
        try:
            system_prompt = """You are a helpful assistant powered by the WAY RAG Engine.
Answer questions based on the provided context. If the context doesn't contain relevant information,
say so clearly. Provide accurate, concise answers."""
            
            user_message = f"""Context:
{context}

Question: {query}

Please provide a helpful answer based on the context above."""
            
            # Combine system prompt and user message for Gemini
            full_prompt = f"{system_prompt}\n\n{user_message}"
            
            # Use asyncio to run in timeout context (8 seconds)
            try:
                response = await asyncio.wait_for(
                    asyncio.to_thread(
                        self.llm_model.generate_content,
                        full_prompt,
                        generation_config=genai.types.GenerationConfig(
                            temperature=temperature,
                            max_output_tokens=1000,
                        )
                    ),
                    timeout=8.0
                )
                
                answer = response.text
                
                # Extract confidence from response (mock implementation)
                confidence = 0.85  # Would be calculated based on LLM response quality
                
                return answer, confidence
            
            except asyncio.TimeoutError:
                logger.error("Gemini API call timeout (8 seconds)")
                return "Error: Response generation timeout. Please try again.", 0.0
        
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}", exc_info=True)
            return f"Error: {str(e)}", 0.0
    
    def _calculate_rag_confidence(
        self,
        top_doc_score: float,
        num_relevant_docs: int
    ) -> float:
        """
        Calculate RAG confidence score per Brief v2.0 formula
        
        Formula: rag_confidence = top_doc_score * 0.70 + min(num_relevant_docs / 3.0, 1.0) * 0.30
        
        This formula:
        - 70% weight: Quality of best matching document (semantic relevance)
        - 30% weight: Quantity of relevant documents (normalized to max 3 docs = 100%)
        
        Args:
            top_doc_score: Highest document similarity score (0.0-1.0)
            num_relevant_docs: Number of relevant documents retrieved
            
        Returns:
            RAG confidence score (0.0 to 1.0)
        """
        # Normalize document count (3 docs = max score)
        doc_count_score = min(num_relevant_docs / 3.0, 1.0)
        
        # Apply formula
        rag_confidence = (top_doc_score * 0.70) + (doc_count_score * 0.30)
        
        # Ensure in valid range
        return max(0.0, min(1.0, rag_confidence))
    
    def _format_sources(
        self,
        relevant_docs: List[Tuple[DocumentChunk, float]]
    ) -> List[SourceDocument]:
        """
        Format retrieved documents as SourceDocument objects (v2.0 schema)
        
        Args:
            relevant_docs: Retrieved documents with scores
            
        Returns:
            List of SourceDocument objects with doc_id and category
        """
        sources = []
        for doc, score in relevant_docs:
            source = SourceDocument(
                doc_id=doc.metadata.get("doc_id", doc.id),
                title=doc.metadata.get("title", "Unknown"),
                url=doc.metadata.get("url"),
                content_snippet=doc.content[:500],
                similarity_score=score,
                category=doc.metadata.get("category", "Other"),
                metadata=doc.metadata
            )
            sources.append(source)
        
        return sources
    
    def _create_error_response(self, request: QueryRequest, error_msg: str) -> QueryResponse:
        """
        Create error response with minimal required fields
        
        Args:
            request: Original query request
            error_msg: Error message
            
        Returns:
            QueryResponse with error details
        """
        # Minimal debug info for error case
        debug_info = DebugInfo(
            top_doc_score=0.0,
            num_relevant_docs=0,
            latency_breakdown=LatencyBreakdown(
                search_ms=0.0,
                llm_ms=0.0,
                total_ms=0.0
            ),
            trace_id=request.trace_id
        )
        
        return QueryResponse(
            query=request.query,
            answer=f"Error processing query: {error_msg}",
            rag_confidence=0.0,
            suggested_action="escalate",
            business_signals=BusinessSignals(
                has_action_keywords=False,
                has_urgent_keywords=False,
                query_department_match=False
            ),
            citations=[],
            retrieved_docs=[],
            debug_info=debug_info,
            timestamp=datetime.utcnow()
        )
    
    async def shutdown(self) -> None:
        """Shutdown RAG engine and cleanup resources"""
        try:
            logger.info("Shutting down RAG engine...")
            if self.vector_db:
                self.vector_db = None
            if self.llm_model:
                self.llm_model = None
            if self.embeddings_model:
                self.embeddings_model = None
            logger.info("RAG engine shutdown completed")
        except Exception as e:
            logger.error(f"Error during shutdown: {str(e)}", exc_info=True)