"""
Pydantic Models for WAY RAG Engine
Request and response schemas with validation
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class QueryRequest(BaseModel):
    """Request schema for query processing"""
    query: str = Field(..., min_length=1, max_length=2000, description="User query")
    user_dept: Optional[str] = Field(None, description="User department (IT, HR, Accounting, Other)")
    trace_id: str = Field(..., description="Request trace ID for WUT correlation")
    context: Optional[str] = Field(None, max_length=5000, description="Additional context for the query")
    max_results: int = Field(default=5, ge=1, le=20, description="Maximum number of results to return")
    temperature: float = Field(default=0.7, ge=0.0, le=1.0, description="Temperature for response generation")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "วิธีขอลาประจำปี",
                "user_dept": "HR",
                "trace_id": "abc123def456",
                "context": "ลูกจ้างประจำ",
                "max_results": 5,
                "temperature": 0.7
            }
        }


class SourceDocument(BaseModel):
    """Metadata for a source document"""
    doc_id: str = Field(..., description="Document identifier")
    title: str = Field(..., description="Document title")
    url: Optional[str] = Field(None, description="Document URL")
    content_snippet: str = Field(..., description="Relevant excerpt from the document")
    similarity_score: float = Field(..., ge=0.0, le=1.0, description="Semantic similarity score")
    category: str = Field(..., description="Document category (IT, HR, Accounting, etc.)")
    metadata: Optional[dict] = Field(None, description="Additional document metadata")


class BusinessSignals(BaseModel):
    """Business-level signal detection for query"""
    has_action_keywords: bool = Field(default=False, description="Contains action keywords (ขอ, อนุมัติ, etc.)")
    has_urgent_keywords: bool = Field(default=False, description="Contains urgent keywords (ด่วน, emergency, etc.)")
    query_department_match: bool = Field(default=False, description="Query matches user department")


class LatencyBreakdown(BaseModel):
    """Latency breakdown for performance monitoring"""
    search_ms: float = Field(..., ge=0, description="Vector search latency in milliseconds")
    llm_ms: float = Field(..., ge=0, description="LLM call latency in milliseconds")
    total_ms: float = Field(..., ge=0, description="Total processing latency in milliseconds")


class DebugInfo(BaseModel):
    """Debug information for performance and quality analysis"""
    top_doc_score: float = Field(..., ge=0.0, le=1.0, description="Highest document similarity score")
    num_relevant_docs: int = Field(..., ge=0, description="Number of relevant documents retrieved")
    latency_breakdown: LatencyBreakdown = Field(..., description="Latency breakdown by component")
    trace_id: str = Field(..., description="Request trace ID for correlation")


class QueryResponse(BaseModel):
    """Response schema for query processing (Brief v2.0 compliant)"""
    query: str = Field(..., description="Original user query")
    answer: str = Field(..., description="Generated answer from RAG engine")
    rag_confidence: float = Field(..., ge=0.0, le=1.0, description="RAG confidence score (70% docs + 30% count)")
    suggested_action: str = Field(..., description="Suggested action: 'answer' or 'escalate'")
    business_signals: BusinessSignals = Field(..., description="Business-level signal detection")
    citations: List[str] = Field(default=[], description="List of cited document IDs")
    retrieved_docs: List[SourceDocument] = Field(default=[], description="Retrieved documents with scores")
    debug_info: DebugInfo = Field(..., description="Debug information for monitoring")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "วิธีขอลาประจำปี",
                "answer": "การขอลาประจำปี ต้องกรอกแบบฟอร์มและเสนอให้หัวหน้า...",
                "rag_confidence": 0.92,
                "suggested_action": "answer",
                "business_signals": {
                    "has_action_keywords": True,
                    "has_urgent_keywords": False,
                    "query_department_match": True
                },
                "citations": ["doc_001", "doc_002"],
                "retrieved_docs": [
                    {
                        "doc_id": "doc_001",
                        "title": "HR Leave Policy",
                        "url": "https://...",
                        "content_snippet": "...",
                        "similarity_score": 0.95,
                        "category": "HR",
                        "metadata": {}
                    }
                ],
                "debug_info": {
                    "top_doc_score": 0.95,
                    "num_relevant_docs": 3,
                    "latency_breakdown": {
                        "search_ms": 125.5,
                        "llm_ms": 320.2,
                        "total_ms": 445.7
                    },
                    "trace_id": "abc123def456"
                },
                "timestamp": "2026-01-10T07:45:23Z"
            }
        }


class DocumentChunk(BaseModel):
    """Internal model for document chunks in the vector database"""
    id: str = Field(..., description="Unique chunk identifier")
    content: str = Field(..., description="Chunk content")
    metadata: dict = Field(default_factory=dict, description="Chunk metadata")
    vector: Optional[List[float]] = Field(None, description="Embedding vector")


class VectorSearchRequest(BaseModel):
    """Request for vector search operation"""
    query_vector: List[float] = Field(..., description="Query embedding vector")
    top_k: int = Field(default=5, ge=1, le=100, description="Number of top results")
    score_threshold: float = Field(default=0.0, ge=0.0, le=1.0, description="Minimum similarity score")


class VectorSearchResult(BaseModel):
    """Result from vector search"""
    chunk_id: str
    content: str
    similarity_score: float
    metadata: dict
