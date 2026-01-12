"""
WAY RAG Engine - FastAPI Application
Entry point for the WAY RAG Engine API
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from models import QueryRequest, QueryResponse
from rag_engine import WAYRAGEngine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize RAG Engine
rag_engine = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage RAG engine lifecycle"""
    global rag_engine
    logger.info("Initializing WAY RAG Engine...")
    rag_engine = WAYRAGEngine()
    await rag_engine.initialize()
    yield
    logger.info("Shutting down WAY RAG Engine...")
    await rag_engine.shutdown()


# Create FastAPI app
app = FastAPI(
    title="WAY RAG Engine",
    description="Retrieval-Augmented Generation Engine for the WAY System",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "WAY RAG Engine"}


@app.post("/rag/query", response_model=QueryResponse)
async def process_query(request: QueryRequest) -> QueryResponse:
    """
    Process a query using the WAY RAG Engine
    
    Args:
        request: QueryRequest containing the user query
        
    Returns:
        QueryResponse with generated answer, sources, and confidence score
        
    Raises:
        HTTPException: If RAG engine is not initialized or processing fails
    """
    if rag_engine is None:
        raise HTTPException(status_code=503, detail="RAG Engine not initialized")
    
    try:
        response = await rag_engine.process_query(request)
        return response
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")


@app.post("/rag/batch-query")
async def batch_process_queries(requests: list[QueryRequest]) -> list[QueryResponse]:
    """
    Process multiple queries in batch
    
    Args:
        requests: List of QueryRequest objects
        
    Returns:
        List of QueryResponse objects
    """
    if rag_engine is None:
        raise HTTPException(status_code=503, detail="RAG Engine not initialized")
    
    responses = []
    for request in requests:
        try:
            response = await rag_engine.process_query(request)
            responses.append(response)
        except Exception as e:
            logger.error(f"Error processing query in batch: {str(e)}", exc_info=True)
            responses.append(QueryResponse(
                query=request.query,
                answer="Error processing query",
                sources=[],
                confidence_score=0.0
            ))
    
    return responses


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
