# WAY RAG Engine - WUT Integration Guide

สำหรับทีม WUT ในการ integrate กับ WAY RAG Engine v2.0

---

## 📋 Table of Contents

1. [Quick Start](#quick-start)
2. [API Contract](#api-contract)
3. [Request/Response Examples](#requestresponse-examples)
4. [Business Logic Integration](#business-logic-integration)
5. [Error Handling](#error-handling)
6. [Tracing & Debugging](#tracing--debugging)
7. [Rate Limiting & Performance](#rate-limiting--performance)
8. [Troubleshooting](#troubleshooting)

---

## Quick Start

### 1. WAY Endpoint
```
POST http://way-server:8000/rag/query
```

### 2. Minimal Working Request
```json
{
  "query": "ขอลาประจำปี",
  "trace_id": "req_001_20260110_123456",
  "user_dept": "HR"
}
```

### 3. Minimal Working Response
```json
{
  "query": "ขอลาประจำปี",
  "answer": "...",
  "rag_confidence": 0.85,
  "suggested_action": "answer",
  "business_signals": {
    "has_action_keywords": true,
    "has_urgent_keywords": false,
    "query_department_match": true
  },
  "citations": ["doc_1"],
  "retrieved_docs": [...],
  "debug_info": {...},
  "timestamp": "2026-01-10T07:50:19.496Z"
}
```

---

## API Contract

### Request Schema

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `query` | string | ✅ | 1-2000 chars, user question |
| `trace_id` | string | ✅ | Unique request ID for correlation |
| `user_dept` | string | ❌ | IT, HR, Accounting, Other |
| `context` | string | ❌ | Additional context (max 5000 chars) |
| `max_results` | int | ❌ | 1-20 docs, default 5 |
| `temperature` | float | ❌ | 0.0-1.0, default 0.7 |

### Response Schema

| Field | Type | Always Present | Notes |
|-------|------|-----------------|-------|
| `query` | string | ✅ | Original query |
| `answer` | string | ✅ | Generated answer |
| `rag_confidence` | float | ✅ | 0.0-1.0 score |
| `suggested_action` | string | ✅ | "answer" or "escalate" |
| `business_signals` | object | ✅ | Signal detection |
| `citations` | array[string] | ✅ | Document IDs |
| `retrieved_docs` | array[object] | ✅ | Source documents |
| `debug_info` | object | ✅ | Performance metrics |
| `timestamp` | string | ✅ | ISO8601 datetime |

---

## Request/Response Examples

### Scenario 1: Answer Can Be Provided

```json
// REQUEST
{
  "query": "วิธีขอลาประจำปี",
  "trace_id": "user_123_query_001",
  "user_dept": "HR",
  "max_results": 5
}

// RESPONSE (200 OK)
{
  "query": "วิธีขอลาประจำปี",
  "answer": "การขอลาประจำปี: 1. กรอก form HR001 2. เสนอหัวหน้า 3. รอ อ.มั.ติ",
  "rag_confidence": 0.92,
  "suggested_action": "answer",
  "business_signals": {
    "has_action_keywords": true,
    "has_urgent_keywords": false,
    "query_department_match": true
  },
  "citations": ["doc_hr_001"],
  "retrieved_docs": [
    {
      "doc_id": "doc_hr_001",
      "title": "Leave Policy",
      "url": "https://kb/hr/leave",
      "content_snippet": "...",
      "similarity_score": 0.96,
      "category": "HR"
    }
  ],
  "debug_info": {
    "top_doc_score": 0.96,
    "num_relevant_docs": 1,
    "latency_breakdown": {
      "search_ms": 125.5,
      "llm_ms": 320.2,
      "total_ms": 445.7
    },
    "trace_id": "user_123_query_001"
  },
  "timestamp": "2026-01-10T07:50:19.496Z"
}

// WUT LOGIC
✅ confidence (0.92) >= 0.70 → Show answer to user
✅ has_action_keywords=true → Flag as action request
✅ WUT applies own business rules (e.g., HR safety checks)
```

---

### Scenario 2: Escalation Needed (Low Confidence)

```json
// REQUEST
{
  "query": "ระบบไม่มี KB ดังนี้เลยค่ะ",
  "trace_id": "user_456_query_002",
  "user_dept": "Other"
}

// RESPONSE (200 OK)
{
  "query": "ระบบไม่มี KB ดังนี้เลยค่ะ",
  "answer": "ขออภัย ไม่มีข้อมูลในระบบ KB",
  "rag_confidence": 0.25,
  "suggested_action": "escalate",
  "business_signals": {
    "has_action_keywords": false,
    "has_urgent_keywords": false,
    "query_department_match": false
  },
  "citations": [],
  "retrieved_docs": [],
  "debug_info": {...}
}

// WUT LOGIC
⚠️ confidence (0.25) < 0.70 → suggested_action="escalate"
⚠️ No relevant docs → Route to human agent
⚠️ has_action_keywords=false → No immediate action needed
⚠️ WUT creates ticket and notifies support team
```

---

### Scenario 3: Urgent + Action Keywords

```json
// REQUEST
{
  "query": "ระบบลงเวลา down ด่วน",
  "trace_id": "user_789_query_003",
  "user_dept": "IT"
}

// RESPONSE (200 OK)
{
  "query": "ระบบลงเวลา down ด่วน",
  "answer": "...",
  "rag_confidence": 0.65,
  "suggested_action": "escalate",  // confidence < 0.70
  "business_signals": {
    "has_action_keywords": false,
    "has_urgent_keywords": true,   // ⚠️ URGENT
    "query_department_match": true
  },
  "citations": [],
  "retrieved_docs": [],
  "debug_info": {...}
}

// WUT LOGIC
🔴 suggested_action="escalate" + has_urgent_keywords=true
🔴 WUT gives HIGH PRIORITY to this ticket
🔴 Notify IT support immediately (ASAP)
🔴 User sees "กำลังติดต่อทีมรองรับฉุกเฉิน"
```

---

## Business Logic Integration

### Decision Tree (WAY → WUT)

```
User Question
    ↓
    └─→ WAY /rag/query
        ↓
        ├─ Returns: rag_confidence, suggested_action, business_signals
        ↓
    ┌─→ confidence >= 0.70 AND suggested_action="answer"
    │   └─→ WUT: ANSWER PATH
    │       ├─ Check business rules (HR safety, Accounting limits)
    │       ├─ If safe → Show answer to user
    │       └─ If unsafe → Escalate to specialist
    │
    └─→ confidence < 0.70 OR suggested_action="escalate"
        └─→ WUT: ESCALATION PATH
            ├─ Check has_urgent_keywords
            │  ├─ If true → HIGH priority ticket
            │  └─ If false → NORMAL priority ticket
            ├─ Check has_action_keywords
            │  └─ If true → Flag for specialist review
            └─ Create ticket + notify support
```

### Key Separation of Concerns

| WAY Responsibility | WUT Responsibility |
|---|---|
| ✅ Retrieve relevant docs | ✅ Apply business rules |
| ✅ Generate initial answer | ✅ Validate HR/Accounting policy |
| ✅ Calculate rag_confidence | ✅ Determine final action |
| ✅ Detect keywords | ✅ Route to right department |
| ✅ Flag escalation needs | ✅ Create tickets |
| ❌ Approve/Deny requests | ✅ Approve/Deny requests |
| ❌ Enforce HR rules | ✅ Enforce HR rules |
| ❌ Make final decision | ✅ Make final decision |

---

## Error Handling

### 1. Validation Error (422)

```json
// REQUEST: Missing trace_id
{
  "query": "test"
}

// RESPONSE (422)
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "trace_id"],
      "msg": "Field required"
    }
  ]
}

// WUT ACTION
❌ Return 400 Bad Request to user
❌ Log error with trace
❌ Don't retry
```

---

### 2. LLM Timeout (200 with error answer)

```json
// RESPONSE (200 OK - but with error)
{
  "query": "...",
  "answer": "LLM request timed out (exceeded 8 seconds)",
  "rag_confidence": 0.0,
  "suggested_action": "escalate",
  "debug_info": {
    "latency_breakdown": {
      "llm_ms": 8000.0
    }
  }
}

// WUT ACTION
⚠️ confidence=0.0 → escalate anyway
⚠️ Check debug_info.latency_breakdown.llm_ms
⚠️ If timeout → Route to support with "LLM Timeout" note
⚠️ Retry once after 5 seconds (optional)
```

---

### 3. Service Unavailable (503)

```json
// RESPONSE (503)
{
  "detail": "RAG Engine not initialized"
}

// WUT ACTION
🔴 Return "Service Temporarily Unavailable" to user
🔴 Alert operations team
🔴 Retry after 30 seconds (exponential backoff)
🔴 Don't create ticket yet (transient error)
```

---

### 4. Internal Error (500)

```json
// RESPONSE (500)
{
  "detail": "Query processing failed: ..."
}

// WUT ACTION
🔴 Return generic error to user
🔴 Log full error with trace_id
🔴 Alert support team
🔴 Create ticket for investigation
```

---

## Tracing & Debugging

### Request Correlation

```
WUT → User comes in with request_id = "user_123_action_456"
  ↓
WUT → Call WAY with trace_id = "user_123_action_456"
  ↓
WAY → Process and log all steps with trace_id
  ↓
WAY → Return trace_id in debug_info.trace_id
  ↓
WUT → Can correlate logs across systems using trace_id
```

### Log Inspection

```bash
# On WAY server - view logs for specific trace_id
tail -f /var/log/way.log | grep "user_123_action_456"

# Output example
[2026-01-10 07:50:19] [user_123_action_456] rag_engine - INFO - Processing query: ...
[2026-01-10 07:50:19] [user_123_action_456] rag_engine - INFO - Retrieving documents...
[2026-01-10 07:50:19] [user_123_action_456] rag_engine - INFO - Generated answer...
[2026-01-10 07:50:20] [user_123_action_456] rag_engine - INFO - Confidence: 0.85
```

### Latency Monitoring

```json
// From response debug_info
"latency_breakdown": {
  "search_ms": 125.5,      // Vector search time
  "llm_ms": 320.2,         // LLM call time
  "total_ms": 445.7        // Total processing time
}

// WUT Can set alerts
⚠️ If total_ms > 5000 → Log warning
🔴 If llm_ms >= 8000 → Timeout occurred
📊 Track averages for capacity planning
```

---

## Rate Limiting & Performance

### Recommended Limits

```
QPS (Queries Per Second): 100
Max Concurrent: 50
Timeout: 10 seconds (WAY returns in 8s max)
Retry: 3x with exponential backoff (1s, 2s, 4s)
```

### Circuit Breaker Pattern

```
If WAY returns 503 for 30 seconds:
  → Fail fast: Return error to user immediately
  → Don't queue requests
  → Alert ops team
  → Try again after 60 seconds
```

### Batch Processing

```json
// Use /rag/batch-query for multiple queries
POST /rag/batch-query
[
  {
    "query": "Q1",
    "trace_id": "batch_001_q1"
  },
  {
    "query": "Q2",
    "trace_id": "batch_001_q2"
  }
]

// Returns array of responses in same order
// Useful for batch processing (load testing, cleanup, etc)
```

---

## Troubleshooting

### Issue 1: Low Confidence Scores (< 0.50)

**Symptoms**: Most queries return escalate

**Root Causes**:
- KB doesn't have relevant documents
- Query is out-of-domain
- Embedding model doesn't match query language

**Solutions**:
1. Check `retrieved_docs` - are they relevant?
2. If empty → Add more documents to KB
3. If low scores → Update KB content
4. Check `business_signals` → Maybe escalate is correct

---

### Issue 2: LLM Timeouts (every 10-20 requests)

**Symptoms**: Some queries return timeout error

**Root Causes**:
- OpenAI API rate limiting
- Network latency
- Long context causing slow processing

**Solutions**:
1. Check WAY logs for LLM duration
2. Reduce `max_results` in request (less context)
3. Use shorter `temperature` settings
4. Check OpenAI API status
5. Increase `llm_ms` timeout if legitimate

---

### Issue 3: Trace ID Missing in Logs

**Symptoms**: Can't correlate requests in logs

**Root Cause**: Trace ID not passed in request

**Solution**: Always include `trace_id` in every request:
```json
{
  "query": "...",
  "trace_id": "REQUIRED_FIELD"
}
```

---

### Issue 4: Business Signals Not Detected

**Symptoms**: `has_action_keywords` always false

**Root Cause**: Query doesn't match keyword lists

**Check**:
```python
# Thai keywords for action
{"ขอ", "ขออนุมัติ", "อนุมัติ", "จ่าย", "เบิก"}

# English keywords
{"request", "approve", "approval", "pay", "payment"}
```

If your query uses different words, update KB with canonical terms

---

### Issue 5: Wrong Department Match

**Symptoms**: `query_department_match` incorrect

**Possible**: Department name not matched

**Solution**: Pass correct `user_dept`:
```json
{
  "user_dept": "HR"     // ✅ Correct
  // vs
  "user_dept": "human resources"  // ❌ Won't match
}
```

---

## Support & Contact

**WAY Team**: way-team@company.com  
**Slack Channel**: #way-rag-engine  
**GitHub Issues**: https://github.com/company/way-rag

---

## Appendix: Confidence Formula

```
rag_confidence = top_doc_score * 0.70 + min(num_relevant_docs / 3.0, 1.0) * 0.30

Example Calculations:
- Top doc = 0.95, 1 doc found → 0.95*0.70 + min(1/3,1)*0.30 = 0.665 + 0.1 = 0.765
- Top doc = 0.90, 3 docs found → 0.90*0.70 + min(3/3,1)*0.30 = 0.63 + 0.30 = 0.93
- Top doc = 0.50, 0 docs found → 0.50*0.70 + min(0/3,1)*0.30 = 0.35 + 0.0 = 0.35
- Top doc = 1.0, 5 docs found → 1.0*0.70 + min(5/3,1)*0.30 = 0.70 + 0.30 = 1.0
```

---

**Document Version**: v2.0  
**Last Updated**: 2026-01-10T07:50:19Z  
**Status**: Ready for Integration
