# WAY RAG Engine - Monitoring & Alerting Setup

Production monitoring configuration

---

## 📊 Metrics to Track

### Application Metrics (via Prometheus)

```
# Response Time (Latency)
way_rag_query_duration_seconds (histogram)
  - Labels: endpoint, status
  - Buckets: [0.1, 0.5, 1.0, 2.0, 5.0, 8.0]

# Request Count
way_rag_queries_total (counter)
  - Labels: endpoint, status, department

# Confidence Score Distribution
way_rag_confidence_score (histogram)
  - Labels: action (answer/escalate)
  - Buckets: [0.0, 0.3, 0.5, 0.7, 0.9, 1.0]

# Business Signals Detection
way_rag_action_keywords_detected_total (counter)
way_rag_urgent_keywords_detected_total (counter)

# Error Count
way_rag_errors_total (counter)
  - Labels: error_type (timeout, validation, llm, db)

# LLM API Latency
way_rag_llm_duration_seconds (histogram)
  - Labels: status
  - Buckets: [0.1, 1.0, 5.0, 8.0]

# Vector DB Query Time
way_rag_vector_search_duration_seconds (histogram)
```

### System Metrics

```
# CPU Usage
node_cpu_seconds_total

# Memory Usage
node_memory_MemAvailable_bytes
node_memory_MemTotal_bytes

# Disk Usage
node_filesystem_avail_bytes{mountpoint="/"}

# Network I/O
node_network_receive_bytes_total
node_network_transmit_bytes_total
```

### Business Metrics

```
# Escalation Rate
way_rag_escalation_rate = escalate_count / total_queries

# Average Confidence
way_rag_avg_confidence = sum(confidence) / count

# KB Coverage
way_rag_docs_retrieved_total (counter)
  - Shows how many times KB helped answer

# Cost per Query
way_rag_openai_cost_per_query
```

---

## 🔔 Alert Rules

### Critical Alerts (Page On-Call)

```yaml
# 1. Service Down
alert: WAYRAGServiceDown
  expr: up{job="way-rag"} == 0
  for: 5m
  labels:
    severity: critical
  annotations:
    summary: "WAY RAG Engine is down"
    runbook: "https://wiki/runbooks/way-down"

# 2. High Error Rate (> 5%)
alert: WAYRAGHighErrorRate
  expr: rate(way_rag_errors_total[5m]) / rate(way_rag_queries_total[5m]) > 0.05
  for: 10m
  labels:
    severity: critical
  annotations:
    summary: "Error rate > 5% for 10 minutes"

# 3. LLM Timeouts Increasing (> 10%)
alert: WAYRAGHighTimeoutRate
  expr: rate(way_rag_errors_total{error_type="timeout"}[5m]) > 0.10
  for: 5m
  labels:
    severity: critical
  annotations:
    summary: "LLM timeouts > 10%"

# 4. High Latency (p99 > 5s)
alert: WAYRAGHighLatency
  expr: histogram_quantile(0.99, way_rag_query_duration_seconds) > 5
  for: 10m
  labels:
    severity: critical
  annotations:
    summary: "p99 latency > 5 seconds"

# 5. Database Connection Failed
alert: WAYRAGQdrantDown
  expr: up{job="qdrant"} == 0
  for: 5m
  labels:
    severity: critical
  annotations:
    summary: "Qdrant database is down"
```

### Warning Alerts (Email/Slack)

```yaml
# 1. Moderate Error Rate (1-5%)
alert: WAYRAGModerateErrorRate
  expr: rate(way_rag_errors_total[5m]) / rate(way_rag_queries_total[5m]) > 0.01
  for: 15m
  labels:
    severity: warning
  annotations:
    summary: "Error rate 1-5%"

# 2. Memory Usage High (> 80%)
alert: WAYRAGHighMemory
  expr: (1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) > 0.8
  for: 10m
  labels:
    severity: warning
  annotations:
    summary: "Memory usage > 80%"

# 3. Escalation Rate Increasing (> 40%)
alert: WAYRAGHighEscalationRate
  expr: way_rag_escalation_rate > 0.4
  for: 30m
  labels:
    severity: warning
  annotations:
    summary: "Escalation rate > 40%"

# 4. Low Confidence Answers (avg < 0.6)
alert: WAYRAGLowConfidence
  expr: way_rag_avg_confidence < 0.6
  for: 30m
  labels:
    severity: warning
  annotations:
    summary: "Average confidence score low"
```

---

## 📈 Dashboards

### Dashboard 1: System Health (Real-time)

```
Layout:
┌─────────────────────────────────────┐
│  Service Status  │  Error Rate %     │
│      ✅ UP       │      1.2%         │
├─────────────────────────────────────┤
│  P50 Latency  │  P99 Latency (Max) │
│     145ms     │      4.2s (8s)     │
├─────────────────────────────────────┤
│  Memory Usage │  CPU Usage         │
│     62%       │      28%           │
├─────────────────────────────────────┤
│  Total Queries (24h): 12,450        │
│  Success Rate: 98.8%                │
└─────────────────────────────────────┘
```

### Dashboard 2: RAG Performance (Business View)

```
Layout:
┌─────────────────────────────────────┐
│  Avg Confidence  │  Escalation Rate  │
│      0.78        │      22%          │
├─────────────────────────────────────┤
│  Top Categories                     │
│  HR: 45%  IT: 30%  ACC: 20%  Oth: 5%│
├─────────────────────────────────────┤
│  Action Keywords Detected: 234      │
│  Urgent Keywords Detected: 45       │
├─────────────────────────────────────┤
│  Queries by Department              │
│  [Chart showing distribution]       │
└─────────────────────────────────────┘
```

### Dashboard 3: Dependencies (External)

```
Layout:
┌─────────────────────────────────────┐
│  OpenAI API Status                  │
│  ✅ Available  │  RPM: 3000/3500    │
├─────────────────────────────────────┤
│  Qdrant Database                    │
│  ✅ Healthy   │  Docs: 11,234      │
├─────────────────────────────────────┤
│  LLM Performance                    │
│  Avg Response: 320ms  │  Timeouts: 0│
├─────────────────────────────────────┤
│  Vector Search Performance          │
│  Avg Search: 125ms    │  p99: 450ms │
└─────────────────────────────────────┘
```

---

## 🔍 Logging Strategy

### Log Levels

```
DEBUG:   Detailed flow (development only)
INFO:    Key events (requests, completions)
WARNING: Degraded performance, retries
ERROR:   Failures that need investigation
CRITICAL: Service-level failures
```

### Log Format

```json
{
  "timestamp": "2026-01-10T07:58:19Z",
  "level": "INFO",
  "trace_id": "user_123_query_001",
  "service": "way-rag",
  "event": "query_processed",
  "user_dept": "HR",
  "confidence": 0.92,
  "latency_ms": 445,
  "doc_count": 2,
  "message": "Query processed successfully"
}
```

### Log Aggregation

```
ELK Stack / Splunk / CloudWatch:
- Ship all logs to centralized location
- Index by trace_id for correlation
- Retention: 30 days minimum
- Searchable fields:
  * trace_id (correlate across services)
  * user_dept (segment by department)
  * confidence (track quality)
  * latency_ms (performance)
  * error_type (debug failures)
```

---

## 📞 On-Call Procedures

### Incident Classification

```
CRITICAL (0 min SLA):
  - Service down (0% uptime)
  - Error rate > 10%
  - LLM API down
  - Data loss
  → Page on-call engineer immediately

HIGH (15 min SLA):
  - Error rate 5-10%
  - Latency > 8 seconds
  - Database issues
  → Alert on-call engineer

MEDIUM (1 hour SLA):
  - Error rate 1-5%
  - Performance degradation
  - Low confidence trend
  → Email on-call team

LOW (next business day):
  - Warning alerts
  - Documentation updates
  → Create ticket
```

### Escalation Path

```
Level 1: Automated Monitoring
  → Sends alert to Slack #way-rag-alerts

Level 2: On-Call Engineer (First Responder)
  → Acknowledges alert
  → Checks service status
  → Attempts immediate fixes

Level 3: WAY Team Lead
  → Contacted if Level 2 can't resolve in 15 min
  → Makes decisions on rollback/escalation

Level 4: Director / VP
  → Contacted if service down > 1 hour
  → Authorizes emergency changes
```

### On-Call Runbook

```
SCENARIO: Service Down

1. (1 min) Verify service is actually down
   curl http://localhost:8000/health
   
2. (2 min) Check logs for errors
   tail -f logs/way.log | grep ERROR
   
3. (5 min) Check dependencies
   - Qdrant: curl http://localhost:6333/health
   - OpenAI: Check https://status.openai.com
   
4. (10 min) Restart service
   docker-compose restart way-rag-engine
   
5. (15 min) If still down, rollback
   git checkout main~1
   docker-compose up -d
   
6. (20 min) Investigate root cause
   Review logs, check metrics
   
7. (30 min) Create incident report
   Document what happened and why
```

---

## 📊 Metrics Export Format

### Prometheus Metrics Endpoint

```
GET /metrics

# HELP way_rag_queries_total Total number of queries processed
# TYPE way_rag_queries_total counter
way_rag_queries_total{endpoint="/rag/query",status="200"} 1523
way_rag_queries_total{endpoint="/rag/query",status="500"} 12

# HELP way_rag_query_duration_seconds Query processing time
# TYPE way_rag_query_duration_seconds histogram
way_rag_query_duration_seconds_bucket{endpoint="/rag/query",le="0.1"} 234
way_rag_query_duration_seconds_bucket{endpoint="/rag/query",le="0.5"} 1021
way_rag_query_duration_seconds_bucket{endpoint="/rag/query",le="1.0"} 1456
way_rag_query_duration_seconds_bucket{endpoint="/rag/query",le="+Inf"} 1523
way_rag_query_duration_seconds_count{endpoint="/rag/query"} 1523
way_rag_query_duration_seconds_sum{endpoint="/rag/query"} 523.45
```

---

## 🎯 SLA & Metrics

### Service Level Indicators (SLIs)

```
Availability (Uptime):
  Target: 99.9%
  Measured: Successful responses / Total requests

Latency (Response Time):
  Target: p95 < 500ms, p99 < 2s
  Measured: Query duration percentiles

Error Rate:
  Target: < 1%
  Measured: Failed requests / Total requests

Escalation Rate:
  Target: < 30%
  Measured: Escalate actions / Total queries

Confidence Score:
  Target: avg >= 0.70
  Measured: Average confidence across all queries
```

### Service Level Objectives (SLOs)

```
Uptime SLO:    99.9%  (2.4 hours downtime/month)
Latency SLO:   p99 < 2 seconds
Error SLO:     < 1% error rate
Escalation SLO: < 35%
Confidence SLO: >= 0.65 average
```

---

## 🔐 Audit & Compliance Logging

### Compliance Requirements

```
Log all:
- Query processed (what question was asked)
- Confidence score (was the answer reliable)
- Data sources used (which documents were cited)
- User department (who asked)
- Timestamp (when it happened)
- Trace ID (for investigation)

NOT logged:
- LLM responses (too large)
- Full document contents (privacy)
- OpenAI API tokens (security)
```

### Retention Policy

```
Application Logs:  30 days
Audit Logs:        90 days (compliance)
Performance Data:  12 months
Error Dumps:       7 days
```

---

**Monitoring Setup Version**: 1.0  
**Last Updated**: 2026-01-10  
**Owner**: DevOps Team
