# WAY RAG Engine - API Examples (Brief v2.0)

สารพัดตัวอย่าง API requests และ responses ตามสกีมา v2.0

---

## 1️⃣ Basic Query (High Confidence)

### Request
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -H "X-Trace-ID: trace_001" \
  -d '{
    "query": "วิธีขอลาประจำปี",
    "trace_id": "trace_001",
    "user_dept": "HR",
    "max_results": 5,
    "temperature": 0.7
  }'
```

### Response (200 OK)
```json
{
  "query": "วิธีขอลาประจำปี",
  "answer": "การขอลาประจำปี ต้องกรอกแบบฟอร์มตามขั้นตอน: 1. กรอกแบบฟอร์ม HR001 2. เสนอให้หัวหน้า 3. รอการอนุมัติ",
  "rag_confidence": 0.92,
  "suggested_action": "answer",
  "business_signals": {
    "has_action_keywords": true,
    "has_urgent_keywords": false,
    "query_department_match": true
  },
  "citations": ["doc_hr_001", "doc_hr_002"],
  "retrieved_docs": [
    {
      "doc_id": "doc_hr_001",
      "title": "HR Leave Policy 2025",
      "url": "https://kb.company.com/hr/leave-policy",
      "content_snippet": "การขอลาประจำปี ทำให้เพื่อ สร้าง work-life balance...",
      "similarity_score": 0.96,
      "category": "HR",
      "metadata": {
        "version": "2.0",
        "last_updated": "2025-12-15"
      }
    },
    {
      "doc_id": "doc_hr_002",
      "title": "Leave Request Form",
      "url": "https://kb.company.com/hr/forms",
      "content_snippet": "แบบฟอร์ม HR001 สำหรับขอลา...",
      "similarity_score": 0.91,
      "category": "HR",
      "metadata": {
        "form_type": "HR001"
      }
    }
  ],
  "debug_info": {
    "top_doc_score": 0.96,
    "num_relevant_docs": 2,
    "latency_breakdown": {
      "search_ms": 125.5,
      "llm_ms": 320.2,
      "total_ms": 445.7
    },
    "trace_id": "trace_001"
  },
  "timestamp": "2026-01-10T07:50:19.496Z"
}
```

---

## 2️⃣ Urgent Action Request (Escalate)

### Request
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "ระบบลงเวลา down ด่วน ต้องไป IT ยังไง",
    "trace_id": "trace_002",
    "user_dept": "IT",
    "max_results": 3
  }'
```

### Response (200 OK)
```json
{
  "query": "ระบบลงเวลา down ด่วน ต้องไป IT ยังไง",
  "answer": "ข้อมูลไม่เพียงพอสำหรับตอบคำถามนี้ กรุณาติดต่อทีม IT Support โดยตรง หรือเปิด ticket ผ่านระบบ ticketing",
  "rag_confidence": 0.45,
  "suggested_action": "escalate",
  "business_signals": {
    "has_action_keywords": false,
    "has_urgent_keywords": true,
    "query_department_match": true
  },
  "citations": [],
  "retrieved_docs": [
    {
      "doc_id": "doc_it_001",
      "title": "IT Support Contact",
      "url": "https://kb.company.com/it/support",
      "content_snippet": "IT Support team available...",
      "similarity_score": 0.68,
      "category": "IT",
      "metadata": {}
    }
  ],
  "debug_info": {
    "top_doc_score": 0.68,
    "num_relevant_docs": 1,
    "latency_breakdown": {
      "search_ms": 98.3,
      "llm_ms": 285.5,
      "total_ms": 383.8
    },
    "trace_id": "trace_002"
  },
  "timestamp": "2026-01-10T07:50:25.123Z"
}
```

---

## 3️⃣ Accounting Payment Request (Action Keywords)

### Request
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "ขออนุมัติจ่ายเงินเบิก 50000 บาท",
    "trace_id": "trace_003",
    "user_dept": "Accounting",
    "max_results": 5
  }'
```

### Response (200 OK)
```json
{
  "query": "ขออนุมัติจ่ายเงินเบิก 50000 บาท",
  "answer": "การอนุมัติจ่ายเงินจำเป็นต้อง: 1. มีใบเสร็จจริง 2. ผ่านการตรวจสอบบัญชี 3. ลงนามจากผู้มีอำนาจ",
  "rag_confidence": 0.88,
  "suggested_action": "answer",
  "business_signals": {
    "has_action_keywords": true,
    "has_urgent_keywords": false,
    "query_department_match": true
  },
  "citations": ["doc_acc_001", "doc_acc_003"],
  "retrieved_docs": [
    {
      "doc_id": "doc_acc_001",
      "title": "Payment Authorization Policy",
      "url": "https://kb.company.com/accounting/payments",
      "content_snippet": "All payments require approval from authorized personnel...",
      "similarity_score": 0.94,
      "category": "Accounting",
      "metadata": {
        "approval_amount": "50000"
      }
    }
  ],
  "debug_info": {
    "top_doc_score": 0.94,
    "num_relevant_docs": 2,
    "latency_breakdown": {
      "search_ms": 112.1,
      "llm_ms": 305.6,
      "total_ms": 417.7
    },
    "trace_id": "trace_003"
  },
  "timestamp": "2026-01-10T07:50:31.789Z"
}
```

---

## 4️⃣ Mixed Language Query

### Request
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How to request sick leave? วิธีขอลาป่วย",
    "trace_id": "trace_004",
    "user_dept": "HR"
  }'
```

### Response (200 OK)
```json
{
  "query": "How to request sick leave? วิธีขอลาป่วย",
  "answer": "การขอลาป่วย สามารถขอได้อย่างรวดเร็ว โดยแจ้งให้หัวหน้าทราบเสียก่อน จากนั้นส่งใบรับรองแพทย์ภายใน 3 วัน",
  "rag_confidence": 0.89,
  "suggested_action": "answer",
  "business_signals": {
    "has_action_keywords": true,
    "has_urgent_keywords": false,
    "query_department_match": true
  },
  "citations": ["doc_hr_003"],
  "retrieved_docs": [
    {
      "doc_id": "doc_hr_003",
      "title": "Sick Leave Procedure",
      "url": "https://kb.company.com/hr/sick-leave",
      "content_snippet": "Sick leave can be requested with medical certificate...",
      "similarity_score": 0.93,
      "category": "HR",
      "metadata": {
        "language": "bilingual",
        "process_days": 3
      }
    }
  ],
  "debug_info": {
    "top_doc_score": 0.93,
    "num_relevant_docs": 1,
    "latency_breakdown": {
      "search_ms": 142.3,
      "llm_ms": 298.7,
      "total_ms": 441.0
    },
    "trace_id": "trace_004"
  },
  "timestamp": "2026-01-10T07:50:37.456Z"
}
```

---

## 5️⃣ Low Confidence - Out of Domain

### Request
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "วิธีทำโจทย์คณิตศาสตร์",
    "trace_id": "trace_005",
    "user_dept": "IT"
  }'
```

### Response (200 OK)
```json
{
  "query": "วิธีทำโจทย์คณิตศาสตร์",
  "answer": "ขออภัย ไม่มีข้อมูลในระบบ KB สำหรับคำถามนี้",
  "rag_confidence": 0.30,
  "suggested_action": "escalate",
  "business_signals": {
    "has_action_keywords": false,
    "has_urgent_keywords": false,
    "query_department_match": false
  },
  "citations": [],
  "retrieved_docs": [],
  "debug_info": {
    "top_doc_score": 0.0,
    "num_relevant_docs": 0,
    "latency_breakdown": {
      "search_ms": 156.2,
      "llm_ms": 0.0,
      "total_ms": 156.2
    },
    "trace_id": "trace_005"
  },
  "timestamp": "2026-01-10T07:50:43.125Z"
}
```

---

## 6️⃣ LLM Timeout Error

### Request
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "ยาวมากมายเลยใจ " + ("x" * 5000),
    "trace_id": "trace_006"
  }'
```

### Response (200 OK - with error)
```json
{
  "query": "ยาวมากมายเลยใจ xx...",
  "answer": "LLM request timed out (exceeded 8 seconds)",
  "rag_confidence": 0.0,
  "suggested_action": "escalate",
  "business_signals": {
    "has_action_keywords": false,
    "has_urgent_keywords": false,
    "query_department_match": false
  },
  "citations": [],
  "retrieved_docs": [],
  "debug_info": {
    "top_doc_score": 0.0,
    "num_relevant_docs": 0,
    "latency_breakdown": {
      "search_ms": 234.5,
      "llm_ms": 8000.0,
      "total_ms": 8234.5
    },
    "trace_id": "trace_006"
  },
  "timestamp": "2026-01-10T07:50:49.999Z"
}
```

---

## 7️⃣ Batch Query Request

### Request
```bash
curl -X POST http://localhost:8000/rag/batch-query \
  -H "Content-Type: application/json" \
  -d '[
    {
      "query": "วิธีขอลาประจำปี",
      "trace_id": "batch_001",
      "user_dept": "HR"
    },
    {
      "query": "ขออนุมัติจ่ายเงิน",
      "trace_id": "batch_002",
      "user_dept": "Accounting"
    },
    {
      "query": "ระบบ down",
      "trace_id": "batch_003",
      "user_dept": "IT"
    }
  ]'
```

### Response (200 OK)
```json
[
  {
    "query": "วิธีขอลาประจำปี",
    "answer": "การขอลาประจำปี ต้องกรอกแบบฟอร์ม HR001...",
    "rag_confidence": 0.92,
    "suggested_action": "answer",
    "business_signals": {
      "has_action_keywords": true,
      "has_urgent_keywords": false,
      "query_department_match": true
    },
    "citations": ["doc_hr_001"],
    "retrieved_docs": [...],
    "debug_info": {
      "top_doc_score": 0.96,
      "num_relevant_docs": 2,
      "latency_breakdown": {
        "search_ms": 125.5,
        "llm_ms": 320.2,
        "total_ms": 445.7
      },
      "trace_id": "batch_001"
    },
    "timestamp": "2026-01-10T07:50:55.001Z"
  },
  {
    "query": "ขออนุมัติจ่ายเงิน",
    "answer": "การขออนุมัติจ่ายเงิน ต้อง...",
    "rag_confidence": 0.88,
    "suggested_action": "answer",
    "business_signals": {
      "has_action_keywords": true,
      "has_urgent_keywords": false,
      "query_department_match": true
    },
    "citations": ["doc_acc_001"],
    "retrieved_docs": [...],
    "debug_info": {
      "top_doc_score": 0.94,
      "num_relevant_docs": 2,
      "latency_breakdown": {
        "search_ms": 112.1,
        "llm_ms": 305.6,
        "total_ms": 417.7
      },
      "trace_id": "batch_002"
    },
    "timestamp": "2026-01-10T07:50:56.234Z"
  },
  {
    "query": "ระบบ down",
    "answer": "ข้อมูลไม่เพียงพอ กรุณาติดต่อ IT Support",
    "rag_confidence": 0.45,
    "suggested_action": "escalate",
    "business_signals": {
      "has_action_keywords": false,
      "has_urgent_keywords": true,
      "query_department_match": true
    },
    "citations": [],
    "retrieved_docs": [...],
    "debug_info": {
      "top_doc_score": 0.68,
      "num_relevant_docs": 1,
      "latency_breakdown": {
        "search_ms": 98.3,
        "llm_ms": 285.5,
        "total_ms": 383.8
      },
      "trace_id": "batch_003"
    },
    "timestamp": "2026-01-10T07:50:57.567Z"
  }
]
```

---

## Error Cases

### 8️⃣ Invalid Request (Missing trace_id)

#### Request
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"query": "test"}'
```

#### Response (422 Unprocessable Entity)
```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "trace_id"],
      "msg": "Field required",
      "input": {"query": "test"}
    }
  ]
}
```

---

### 9️⃣ Empty Query

#### Request
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"query": "", "trace_id": "trace_007"}'
```

#### Response (422 Unprocessable Entity)
```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "query"],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {"min_length": 1}
    }
  ]
}
```

---

### 🔟 Service Unavailable

#### Request
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"query": "test", "trace_id": "trace_008"}'
```

#### Response (503 Service Unavailable)
```json
{
  "detail": "RAG Engine not initialized"
}
```

---

## Health Check

### Request
```bash
curl http://localhost:8000/health
```

### Response (200 OK)
```json
{
  "status": "healthy",
  "service": "WAY RAG Engine"
}
```

---

## Key Points for WUT Integration

1. **Every request ต้องมี `trace_id`** - ใช้สำหรับ correlation logging
2. **Response ตรงกับสกีมา v2.0** - 11 fields รวม `rag_confidence`, `suggested_action`, `business_signals`
3. **`suggested_action` ตัดสินใจ escalate หรือไม่**:
   - `"answer"` → confidence >= 0.70 → ตอบได้เลย
   - `"escalate"` → confidence < 0.70 → ต้องให้ human review
4. **`business_signals` เป็น metadata only** - WAY detect ส่งให้ WUT, WUT ตัดสินใจเอง
5. **LLM timeout ใน 8 seconds** → response ตาม error case
6. **Trace ID returned ใน response** → ใช้ debug ถ้ามี issue

---

**API Version**: v2.0 (Brief Compliant)  
**Last Updated**: 2026-01-10  
**Status**: Production Ready
