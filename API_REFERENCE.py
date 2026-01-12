"""
WAY RAG Engine - API Reference Guide
Complete documentation of all endpoints and schemas
"""

# API BASE URL
# Local Development: http://localhost:8000
# Production: Configure via API_HOST and API_PORT environment variables

# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

GET /health
"""
Health check endpoint - verify service is running and healthy.

Response:
  Status: 200 OK
  {
    "status": "healthy",
    "service": "WAY RAG Engine"
  }

Example:
  curl http://localhost:8000/health
"""

# ============================================================================
# SINGLE QUERY PROCESSING
# ============================================================================

POST /query
"""
Process a single query using RAG pipeline.

Request Body:
  {
    "query": str (required, 1-2000 chars)
      - The user's question or query
    
    "context": str | null (optional, max 5000 chars)
      - Additional context to help answer the query
    
    "max_results": int (default=5, range=1-20)
      - Maximum number of source documents to retrieve
    
    "temperature": float (default=0.7, range=0.0-1.0)
      - Controls randomness in response generation
      - Lower = more deterministic
      - Higher = more creative/random
  }

Response (200 OK):
  {
    "query": str
      - The original user query
    
    "answer": str
      - Generated answer from the RAG engine
    
    "sources": [
      {
        "title": str
          - Document title
        
        "url": str | null
          - Document URL (if available)
        
        "content_snippet": str
          - Relevant excerpt from the document (first 500 chars)
        
        "similarity_score": float (0.0-1.0)
          - How similar this document is to the query
        
        "metadata": dict | null
          - Additional document metadata
      },
      ...
    ]
      - List of source documents used to generate answer
    
    "confidence_score": float (0.0-1.0)
      - Overall confidence in the answer
      - Calculated as: (answer_confidence * 0.6) + (avg_doc_similarity * 0.4)
    
    "processing_time_ms": float
      - Time taken to process the query in milliseconds
    
    "timestamp": ISO8601 datetime
      - When the response was generated
  }

Error Response (500):
  {
    "detail": str
      - Error message describing what went wrong
  }

Examples:

Example 1: Basic Query
  Request:
    POST /query
    Content-Type: application/json
    
    {
      "query": "How do I reset my password?"
    }
  
  Response (200):
    {
      "query": "How do I reset my password?",
      "answer": "To reset your password, navigate to the login page and click 'Forgot Password'. Follow the instructions sent to your email.",
      "sources": [
        {
          "title": "Account Security Guide",
          "url": "https://docs.example.com/security",
          "content_snippet": "To reset your password, click Forgot Password on the login page...",
          "similarity_score": 0.95,
          "metadata": {"section": "password-reset", "updated": "2024-12-15"}
        }
      ],
      "confidence_score": 0.92,
      "processing_time_ms": 245.5,
      "timestamp": "2026-01-10T07:28:30.354Z"
    }

Example 2: Query with Context
  Request:
    POST /query
    Content-Type: application/json
    
    {
      "query": "How do I export my data?",
      "context": "I'm a paid subscriber with sensitive data",
      "max_results": 3,
      "temperature": 0.5
    }
  
  Response (200):
    {
      "query": "How do I export my data?",
      "answer": "As a paid subscriber, you can export your data in CSV, JSON, or XML formats. Go to Settings > Data Export...",
      "sources": [...],
      "confidence_score": 0.88,
      "processing_time_ms": 312.1,
      "timestamp": "2026-01-10T07:28:35.123Z"
    }

Example 3: Query with Low Confidence
  Request:
    POST /query
    Content-Type: application/json
    
    {
      "query": "Very obscure technical detail about internal systems"
    }
  
  Response (200):
    {
      "query": "Very obscure technical detail about internal systems",
      "answer": "I don't have reliable information about this topic in my knowledge base.",
      "sources": [],
      "confidence_score": 0.32,
      "processing_time_ms": 198.3,
      "timestamp": "2026-01-10T07:28:40.456Z"
    }
"""

# ============================================================================
# BATCH QUERY PROCESSING
# ============================================================================

POST /batch-query
"""
Process multiple queries in a single batch request.

Request Body:
  [
    {
      "query": str (required)
      "context": str | null (optional)
      "max_results": int (optional, default=5)
      "temperature": float (optional, default=0.7)
    },
    {
      "query": str (required)
      ...
    },
    ...
  ]
  - Array of QueryRequest objects

Response (200 OK):
  [
    QueryResponse,
    QueryResponse,
    ...
  ]
  - Array of QueryResponse objects in the same order as input
  - Errors in individual queries don't fail the entire batch
  - Failed queries return confidence_score=0.0 and error message

Example:

  Request:
    POST /batch-query
    Content-Type: application/json
    
    [
      {
        "query": "What is the refund policy?"
      },
      {
        "query": "How do I contact support?"
      },
      {
        "query": "Can I cancel my subscription anytime?"
      }
    ]
  
  Response (200):
    [
      {
        "query": "What is the refund policy?",
        "answer": "We offer a 30-day money-back guarantee...",
        "sources": [...],
        "confidence_score": 0.91,
        "processing_time_ms": 234.2,
        "timestamp": "2026-01-10T07:28:45.789Z"
      },
      {
        "query": "How do I contact support?",
        "answer": "You can reach our support team via email, chat, or phone...",
        "sources": [...],
        "confidence_score": 0.94,
        "processing_time_ms": 267.5,
        "timestamp": "2026-01-10T07:28:46.012Z"
      },
      {
        "query": "Can I cancel my subscription anytime?",
        "answer": "Yes, you can cancel anytime from your account settings...",
        "sources": [...],
        "confidence_score": 0.89,
        "processing_time_ms": 245.8,
        "timestamp": "2026-01-10T07:28:46.235Z"
      }
    ]
"""

# ============================================================================
# ERROR RESPONSES
# ============================================================================

"""
Error Response Format:
  Status Code: 4xx or 5xx
  {
    "detail": str
      - Description of what went wrong
  }

Common Error Codes:

  400 Bad Request
    - Invalid input validation failed
    - Required field missing
    - Field value out of range
  
  Example:
    {
      "detail": "1 validation error for QueryRequest
      query
        String should have at least 1 character [type=string_too_short, ...]"
    }

  422 Unprocessable Entity
    - Request body cannot be parsed as JSON
    - Type mismatch in request body
  
  500 Internal Server Error
    - RAG engine not initialized
    - Connection error to external services
    - Unexpected error during processing
  
  Example:
    {
      "detail": "Query processing failed: OpenAI API error"
    }

  503 Service Unavailable
    - RAG engine is shutting down
    - Critical service not available
"""

# ============================================================================
# REQUEST/RESPONSE SCHEMAS
# ============================================================================

"""
QueryRequest Schema:
{
  "type": "object",
  "properties": {
    "query": {
      "type": "string",
      "minLength": 1,
      "maxLength": 2000,
      "description": "User query"
    },
    "context": {
      "type": "string",
      "maxLength": 5000,
      "description": "Additional context for the query"
    },
    "max_results": {
      "type": "integer",
      "minimum": 1,
      "maximum": 20,
      "default": 5,
      "description": "Maximum number of results"
    },
    "temperature": {
      "type": "number",
      "minimum": 0.0,
      "maximum": 1.0,
      "default": 0.7,
      "description": "Temperature for response generation"
    }
  },
  "required": ["query"]
}

QueryResponse Schema:
{
  "type": "object",
  "properties": {
    "query": {
      "type": "string",
      "description": "Original user query"
    },
    "answer": {
      "type": "string",
      "description": "Generated answer from RAG engine"
    },
    "sources": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "title": {"type": "string"},
          "url": {"type": "string", "nullable": true},
          "content_snippet": {"type": "string"},
          "similarity_score": {"type": "number", "minimum": 0.0, "maximum": 1.0},
          "metadata": {"type": "object", "nullable": true}
        }
      },
      "description": "List of source documents"
    },
    "confidence_score": {
      "type": "number",
      "minimum": 0.0,
      "maximum": 1.0,
      "description": "Confidence score for the answer"
    },
    "processing_time_ms": {
      "type": "number",
      "description": "Query processing time in milliseconds"
    },
    "timestamp": {
      "type": "string",
      "format": "date-time",
      "description": "Response timestamp (ISO 8601)"
    }
  },
  "required": ["query", "answer", "confidence_score"]
}
"""

# ============================================================================
# API DOCUMENTATION LINKS
# ============================================================================

"""
Swagger UI (Interactive API Explorer):
  http://localhost:8000/docs

ReDoc (Alternative Documentation):
  http://localhost:8000/redoc

OpenAPI JSON Schema:
  http://localhost:8000/openapi.json
"""
