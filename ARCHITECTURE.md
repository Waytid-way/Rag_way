# WAY RAG Engine - Architecture & Deployment Guide

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                             │
│  (Web Browser, Mobile App, External Services, Other Systems)    │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTP/REST
┌──────────────────────────▼──────────────────────────────────────┐
│                      FASTAPI SERVER                             │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │            Endpoints (main.py)                            │ │
│  │  - GET  /health                                           │ │
│  │  - POST /query                                            │ │
│  │  - POST /batch-query                                      │ │
│  └────────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Middleware: CORS, Validation, Error Handling            │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────────────────────┬──────────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
        ▼                  ▼                  ▼
┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
│   RAG ENGINE     │ │    EMBEDDINGS    │ │   VECTOR DB      │
│   (rag_engine.py)│ │  (SentenceXform) │ │   (Qdrant)       │
│                  │ │                  │ │                  │
│ Query Processing │ │ Text → Vector    │ │ Vector Search    │
│ Orchestration    │ │ Caching          │ │ Document Storage │
│ LLM Calls        │ │ Batch Processing │ │ Similarity Query │
└──────────────────┘ └──────────────────┘ └──────────────────┘
        │                  │                  │
        └──────────────────┼──────────────────┘
                           │
        ┌──────────────────┴──────────────────┐
        │                                     │
        ▼                                     ▼
┌─────────────────────────────────┐ ┌──────────────────────────────┐
│      LLM LAYER                  │ │   DOCUMENT LAYER            │
│  (OpenAI API)                   │ │   (Document Management)     │
│                                 │ │                            │
│  - gpt-3.5-turbo                │ │  - Document Ingestion      │
│  - Prompt Engineering           │ │  - Chunking Strategy       │
│  - Response Generation          │ │  - Metadata Management     │
│  - Temperature Control          │ │  - Vector Embedding       │
└─────────────────────────────────┘ └──────────────────────────────┘
```

## Query Processing Pipeline

```
USER QUERY
    │
    ▼
┌─────────────────────────────────────────┐
│  1. QUERY VALIDATION                    │
│     - Pydantic validation               │
│     - Check constraints                 │
│     - Extract parameters                │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  2. EMBEDDING GENERATION                │
│     - SentenceTransformers encode       │
│     - Convert query to vector           │
│     - 384-dimensional vector (default)  │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  3. VECTOR SEARCH                       │
│     - Query Qdrant collection           │
│     - Retrieve top-k documents          │
│     - Calculate similarity scores       │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  4. CONTEXT PREPARATION                 │
│     - Format retrieved documents        │
│     - Create context string             │
│     - Prepare for LLM                   │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  5. LLM RESPONSE GENERATION             │
│     - Prepare system prompt             │
│     - Call OpenAI GPT-3.5-turbo         │
│     - Apply temperature setting         │
│     - Extract answer text               │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  6. CONFIDENCE CALCULATION              │
│     - Formula: (ans_conf * 0.6) +       │
│                (avg_doc_sim * 0.4)      │
│     - Validate range [0.0, 1.0]        │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  7. RESPONSE FORMATTING                 │
│     - Package answer                    │
│     - Include sources                   │
│     - Add metadata & timestamp          │
│     - Calculate processing time         │
└─────────────────┬───────────────────────┘
                  │
                  ▼
          RESPONSE TO USER
```

## File Organization

```
c:\Users\com\Documents\AI_agents\
│
├── Core Application Files
│   ├── main.py                    # FastAPI entry point
│   ├── rag_engine.py              # RAG engine logic
│   ├── models.py                  # Pydantic schemas
│   ├── config.py                  # Configuration management
│   └── database.py                # Document management
│
├── Testing & Documentation
│   ├── test_engine.py             # Unit tests
│   ├── API_REFERENCE.py           # Detailed API docs
│   ├── README.md                  # Project README
│   ├── IMPLEMENTATION_SUMMARY.md  # Implementation details
│   └── ARCHITECTURE.md            # This file
│
├── Configuration
│   ├── requirements.txt           # Python dependencies
│   └── .env.template              # Environment template
│
└── Quick Start
    └── QUICKSTART.sh              # Bash setup script
```

## Deployment Architectures

### Development Setup

```
Developer Machine
│
├─ Virtual Environment (Python 3.10+)
│  └─ WAY RAG Engine (FastAPI)
│     ├─ SentenceTransformers (CPU)
│     └─ OpenAI Client Library
│
├─ Qdrant (Local Docker)
│  └─ Vector Database Container
│
└─ OpenAI API (Cloud)
   └─ GPT-3.5-turbo Model
```

### Production Deployment (Docker)

```
┌─────────────────────────────────────────────────────┐
│              Kubernetes Cluster / Docker Compose    │
│                                                     │
│  ┌────────────────────────────────────────────┐   │
│  │  Load Balancer (Nginx/HAProxy)             │   │
│  └──────────────────┬─────────────────────────┘   │
│                     │                              │
│     ┌───────────────┼───────────────┐              │
│     │               │               │              │
│  ┌──▼──┐         ┌──▼──┐         ┌──▼──┐          │
│  │ App │  Scale  │ App │  Scale  │ App │  Scale  │
│  │ Pod │─────────│ Pod │─────────│ Pod │─────────│
│  └─────┘         └─────┘         └─────┘          │
│     (WAY RAG)      (WAY RAG)      (WAY RAG)        │
│                                                     │
│  ┌────────────────────────────────────────────┐   │
│  │    Persistent Qdrant Service               │   │
│  │    - StatefulSet                           │   │
│  │    - Persistent Volume                     │   │
│  └────────────────────────────────────────────┘   │
│                                                     │
│  ┌────────────────────────────────────────────┐   │
│  │    Redis Cache (Optional)                  │   │
│  │    - Embedding Cache                       │   │
│  │    - Query Cache                           │   │
│  └────────────────────────────────────────────┘   │
│                                                     │
│  ┌────────────────────────────────────────────┐   │
│  │    Monitoring & Logging                    │   │
│  │    - Prometheus Metrics                    │   │
│  │    - ELK Stack / CloudWatch                │   │
│  └────────────────────────────────────────────┘   │
│                                                     │
└─────────────────────────────────────────────────────┘
         │
         └──────────────────┬──────────────────┐
                            │                  │
                 External Services        Internal
                 - OpenAI API             Services
                 - Document Store        - WUT System
```

### Docker Compose (Recommended for MVP)

```yaml
version: '3.8'
services:
  way-rag:
    build: .
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - QDRANT_URL=http://qdrant:6333
    depends_on:
      - qdrant
    volumes:
      - ./logs:/app/logs

  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"
    volumes:
      - qdrant_data:/qdrant/storage

  # Optional: Redis for caching
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  qdrant_data:
```

## Performance Considerations

### Scalability

| Component | Scaling Strategy |
|-----------|-----------------|
| FastAPI Server | Horizontal - Multiple pods behind load balancer |
| Qdrant Vector DB | Vertical + Read replicas for high load |
| Embedding Generation | Batch processing, caching |
| LLM Calls | Async queue, rate limiting, caching |

### Optimization Opportunities

1. **Caching Layer** - Cache frequent queries and embeddings
2. **Batch Processing** - Group queries for efficient processing
3. **Vector DB Tuning** - Index optimization, partitioning
4. **Model Quantization** - Reduce embedding model size
5. **Request Queuing** - Rate limit API to manage LLM costs

## Monitoring & Observability

### Key Metrics to Track

- **Latency**: Query processing time (ms)
- **Throughput**: Queries processed per second
- **Confidence Scores**: Distribution of answer confidence
- **Cache Hit Rate**: Embedding cache effectiveness
- **Error Rate**: Failed queries percentage
- **API Usage**: Request count by endpoint
- **Cost**: OpenAI API spend

### Logging Strategy

```
Level       | Events
------------|---------------------------------------
DEBUG       | Detailed processing steps
INFO        | Query start/end, initialization
WARNING     | Low confidence results
ERROR       | API failures, validation errors
CRITICAL    | Service down, data corruption
```

## Integration Points

### With WUT System
- **Input**: User queries from WUT
- **Output**: Answers with confidence scores
- **Protocol**: REST API (JSON)
- **Queue**: Optional async job queue

### With Document Management
- **Ingestion**: Scheduled document updates
- **Indexing**: Automatic vector index updates
- **Invalidation**: Cache clearing on updates

### With Analytics
- **Query Logging**: Track user questions
- **Feedback**: Collect user feedback on answers
- **Metrics**: Performance metrics export

## Security Considerations

- API Key Management (OpenAI)
- Input Validation (Pydantic)
- Rate Limiting (to prevent abuse)
- CORS Configuration
- Error Message Sanitization
- Log Redaction (no secrets)
- Environment Isolation (.env files)

## Backup & Disaster Recovery

1. **Vector Database Backups**: Regular Qdrant snapshots
2. **Configuration Backups**: Git version control
3. **Monitoring Alerts**: Automatic notifications
4. **Failover Strategy**: Read replicas of Qdrant
5. **Recovery Procedures**: Documented processes

## Cost Optimization

### Development
- Free tier: OpenAI API (limited)
- Local Qdrant: No additional cost
- Testing: Batch small operations

### Production
- Reserved capacity for OpenAI
- Qdrant cloud or self-hosted
- Cache frequently used queries
- Monitor API usage

---
**Document Version**: 1.0.0
**Last Updated**: 2026-01-10
