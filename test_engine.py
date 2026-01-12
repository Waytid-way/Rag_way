"""
Unit tests for WAY RAG Engine
"""

import pytest
import json
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

from models import QueryRequest, QueryResponse, SourceDocument, DocumentChunk
from rag_engine import WAYRAGEngine


class TestModels:
    """Test Pydantic models"""
    
    def test_query_request_validation(self):
        """Test QueryRequest model validation"""
        # Valid request
        request = QueryRequest(query="Test query")
        assert request.query == "Test query"
        assert request.max_results == 5
        assert request.temperature == 0.7
    
    def test_query_request_invalid_query(self):
        """Test QueryRequest with invalid query"""
        with pytest.raises(ValueError):
            QueryRequest(query="")  # Empty query
    
    def test_query_response_schema(self):
        """Test QueryResponse model"""
        response = QueryResponse(
            query="Test query",
            answer="Test answer",
            sources=[],
            confidence_score=0.85
        )
        assert response.query == "Test query"
        assert response.answer == "Test answer"
        assert response.confidence_score == 0.85
        assert isinstance(response.timestamp, datetime)
    
    def test_source_document_schema(self):
        """Test SourceDocument model"""
        source = SourceDocument(
            title="Test Doc",
            content_snippet="Test content",
            similarity_score=0.95
        )
        assert source.title == "Test Doc"
        assert source.similarity_score == 0.95


class TestWAYRAGEngine:
    """Test WAY RAG Engine"""
    
    @pytest.fixture
    def engine(self):
        """Create engine instance for testing"""
        return WAYRAGEngine()
    
    @pytest.mark.asyncio
    async def test_engine_initialization(self, engine):
        """Test engine initialization"""
        with patch.object(engine, '_init_embeddings_model'):
            with patch.object(engine, '_init_vector_db'):
                with patch.object(engine, '_init_llm_client'):
                    await engine.initialize()
                    assert engine.initialized is True
    
    @pytest.mark.asyncio
    async def test_query_processing(self, engine):
        """Test query processing flow"""
        engine.initialized = True
        engine.embeddings_model = MagicMock()
        engine.embeddings_model.encode = MagicMock(return_value=[0.1, 0.2, 0.3])
        
        request = QueryRequest(query="Test query")
        
        with patch.object(engine, '_embed_text', return_value=[0.1, 0.2]):
            with patch.object(engine, '_retrieve_documents', return_value=[]):
                with patch.object(engine, '_generate_response', return_value=("Test answer", 0.85)):
                    response = await engine.process_query(request)
                    
                    assert response.query == "Test query"
                    assert response.answer == "Test answer"
                    assert 0.0 <= response.confidence_score <= 1.0
    
    @pytest.mark.asyncio
    async def test_confidence_calculation(self, engine):
        """Test confidence score calculation"""
        # Test with no documents
        score = await engine._calculate_confidence(0.85, [])
        assert score == 0.85 * 0.6
        
        # Test with documents
        mock_docs = [
            (MagicMock(), 0.90),
            (MagicMock(), 0.85)
        ]
        score = await engine._calculate_confidence(0.80, mock_docs)
        avg_doc_score = (0.90 + 0.85) / 2
        expected = (0.80 * 0.6) + (avg_doc_score * 0.4)
        assert abs(score - expected) < 0.001


class TestQueryProcessing:
    """Test query processing endpoints"""
    
    @pytest.mark.asyncio
    async def test_valid_query_request(self):
        """Test processing valid query request"""
        request = QueryRequest(
            query="What is the purpose of the WAY system?",
            max_results=3,
            temperature=0.8
        )
        assert request.query == "What is the purpose of the WAY system?"
        assert request.max_results == 3
        assert request.temperature == 0.8
    
    @pytest.mark.asyncio
    async def test_batch_query_validation(self):
        """Test batch query validation"""
        requests = [
            QueryRequest(query="Query 1"),
            QueryRequest(query="Query 2"),
            QueryRequest(query="Query 3")
        ]
        assert len(requests) == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
