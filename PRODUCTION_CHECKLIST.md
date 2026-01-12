# WAY RAG Engine - Production Checklist

ตรวจสอบ readiness ก่อน deploy ไป production

---

## 📋 Pre-Deployment Checklist

### A. Code Quality & Testing

#### Unit Tests
- [ ] Run all tests pass: `pytest test_engine.py -v`
- [ ] Test coverage >= 80%: `pytest --cov=.`
- [ ] No security warnings: `bandit -r .`
- [ ] Code style clean: `flake8 .` or `black --check .`
- [ ] Type checking pass: `mypy .` (optional)

#### Test Results Expected
```bash
test_engine.py::test_models PASSED
test_engine.py::test_rag_engine PASSED
test_engine.py::test_business_signals PASSED
======================== 3 passed in 0.45s ========================
```

#### Integration Tests
- [ ] All 11 test cases from TEST_CASES.md tested manually
- [ ] Each test case returns expected responses
- [ ] Trace IDs properly tracked in logs
- [ ] Timeout handling tested (LLM returns in time)
- [ ] Error cases return correct HTTP codes

### B. Configuration & Secrets

#### Environment Variables
- [ ] `OPENAI_API_KEY` is set and valid
- [ ] `QDRANT_URL` points to correct server
- [ ] `LOG_LEVEL` set to INFO (not DEBUG)
- [ ] No secrets in code (all in .env)
- [ ] `.env` file NOT committed to git
- [ ] `.gitignore` includes `.env`

#### Verification
```bash
# Check no secrets in code
grep -r "sk-" . --include="*.py"  # Should be empty
grep -r "password" . --include="*.py"  # Should be empty

# Check .env exists and is gitignored
ls -la .env  # Should exist
cat .gitignore | grep ".env"  # Should be present
```

### C. API & Database Setup

#### OpenAI API
- [ ] API key is valid and has credits
- [ ] Model `gpt-3.5-turbo` available
- [ ] Rate limits sufficient for expected load
- [ ] Backup LLM provider identified (if critical)

#### Qdrant Vector Database
- [ ] Qdrant running and accessible
- [ ] Collection created with proper schema
- [ ] Sample data loaded (11 documents)
- [ ] Vector dimension matches embedding model (384)
- [ ] Backup/replication configured

#### Database Health Check
```bash
# Test Qdrant connection
curl http://localhost:6333/health

# Expected response
{"status": "ok"}
```

### D. Logging & Monitoring

#### Logging Setup
- [ ] All critical paths log with trace_id
- [ ] Error logging includes stack traces
- [ ] No sensitive data in logs (passwords, tokens)
- [ ] Log rotation configured (if needed)
- [ ] Log level set appropriately

#### Verify Logging
```bash
# Start app and make request
python main.py &
curl -X POST http://localhost:8000/rag/query \
  -d '{"query": "test", "trace_id": "test_001"}'

# Check logs contain trace_id
tail -f logs/* | grep "test_001"  # Should show trace_id
```

#### Monitoring Setup
- [ ] Prometheus/CloudWatch metrics configured (optional)
- [ ] Alert thresholds defined
  - [ ] Response time > 5s → WARNING
  - [ ] Error rate > 5% → CRITICAL
  - [ ] LLM timeout occurring → ALERT
- [ ] Dashboard created for key metrics

### E. Performance & Load Testing

#### Baseline Performance
- [ ] Single query response time: < 1 second (typical)
- [ ] Maximum query response time: < 8 seconds (LLM timeout)
- [ ] Concurrent requests (50): all complete within 15 seconds
- [ ] Memory usage stable (no memory leaks)

#### Load Test Results
```
Test: Single query
Expected: 200-500ms
Actual: _____ ms ✅/❌

Test: 10 concurrent queries
Expected: < 5 seconds
Actual: _____ s ✅/❌

Test: 50 concurrent queries
Expected: < 15 seconds
Actual: _____ s ✅/❌
```

### F. Error Handling & Recovery

#### Error Scenarios Tested
- [ ] LLM timeout (> 8s) → Returns 200 with error message
- [ ] Qdrant unavailable → Returns 503 Service Unavailable
- [ ] Invalid request (missing trace_id) → Returns 422
- [ ] Out of memory → Graceful degradation
- [ ] Network timeout → Proper error response

#### Recovery Procedures Documented
- [ ] How to restart WAY service
- [ ] How to restart Qdrant
- [ ] How to restore from backup
- [ ] Who to contact if critical failure

### G. Security Review

#### Security Checklist
- [ ] No SQL injection risk (uses vector DB, not SQL)
- [ ] No hardcoded credentials
- [ ] Input validation on all fields
- [ ] CORS properly configured
- [ ] Rate limiting configured (optional but recommended)
- [ ] Error messages don't expose internals
- [ ] Logging doesn't contain sensitive data

#### Security Test
```bash
# Try invalid input
curl -X POST http://localhost:8000/rag/query \
  -d '{"query": "<script>alert(1)</script>", "trace_id": "test"}'

# Should return 200 with answer, not execute script
```

### H. Documentation Review

#### Documentation Complete
- [ ] README.md covers installation & usage
- [ ] API_EXAMPLES.md has all 11 scenarios
- [ ] API_REFERENCE.py documents all endpoints
- [ ] ARCHITECTURE.md covers system design
- [ ] WUT_INTEGRATION_GUIDE.md complete
- [ ] Troubleshooting section covers known issues
- [ ] Runbook created for ops team

#### Documentation Accuracy
- [ ] All code examples tested and working
- [ ] API responses match actual responses
- [ ] Configuration examples valid
- [ ] URLs and endpoints correct

### I. Deployment Readiness

#### Docker Setup (if using containers)
- [ ] Dockerfile builds successfully: `docker build -t way-rag:latest .`
- [ ] Docker image runs: `docker run -p 8000:8000 way-rag:latest`
- [ ] docker-compose.yml syntax valid
- [ ] All services start: `docker-compose up`
- [ ] Health checks pass

#### K8s Setup (if using Kubernetes)
- [ ] Deployment manifest created
- [ ] Service manifest created
- [ ] ConfigMap for configuration
- [ ] Secrets for credentials
- [ ] Resource limits defined (CPU, memory)
- [ ] Liveness/readiness probes configured

### J. Backup & Disaster Recovery

#### Backup Strategy
- [ ] Qdrant data backed up regularly
- [ ] Backup location documented
- [ ] Recovery procedure tested
- [ ] RTO (Recovery Time Objective) defined
- [ ] RPO (Recovery Point Objective) defined

#### Backup Verification
```bash
# Test backup restore
# 1. Create backup
docker exec qdrant /bin/bash -c "qdrant backup create"

# 2. Verify backup exists
ls -la /qdrant/storage/backups/

# 3. Document restore procedure
```

### K. Operational Handoff

#### Ops Team Documentation
- [ ] Ops team has access to code
- [ ] On-call procedures documented
- [ ] Escalation procedures defined
- [ ] Contact information for WAY team
- [ ] Known issues and workarounds listed
- [ ] Monitoring dashboard access provided

#### Ops Team Training
- [ ] Ops team trained on system
- [ ] How to check service health
- [ ] How to view logs
- [ ] How to restart service
- [ ] How to contact support

---

## 🚀 Deployment Steps

### Step 1: Final Verification (1 hour)
```bash
# Run all checks
pytest test_engine.py -v
flake8 .
docker build -t way-rag:latest .
docker-compose up -d
sleep 30
curl http://localhost:8000/health
```

### Step 2: Load Sample Data (30 min)
```bash
python load_sample_data.py
```

### Step 3: Smoke Tests (30 min)
```bash
# Test each scenario from TEST_CASES.md
curl -X POST http://localhost:8000/rag/query \
  -d '{"query": "วิธีขอลา", "trace_id": "smoke_001"}'
  
# Should return valid response with confidence > 0.7
```

### Step 4: Performance Baseline (1 hour)
```bash
# Test single query latency
time curl -X POST http://localhost:8000/rag/query \
  -d '{"query": "test", "trace_id": "perf_001"}'

# Test concurrent load
ab -n 100 -c 10 http://localhost:8000/health
```

### Step 5: Production Deploy (2 hours)
```bash
# Option A: Docker Compose
docker-compose -f docker-compose.prod.yml up -d

# Option B: Kubernetes
kubectl apply -f k8s/way-deployment.yaml
kubectl apply -f k8s/way-service.yaml
kubectl wait --for=condition=ready pod \
  -l app=way-rag --timeout=5m

# Option C: Manual
python main.py  # With proper supervisor/systemd
```

### Step 6: Post-Deployment Verification (1 hour)
```bash
# Health check
curl http://localhost:8000/health

# Query test
curl -X POST http://localhost:8000/rag/query \
  -d '{"query": "test", "trace_id": "post_deploy_001"}'

# Check logs
tail -f logs/way.log | grep "post_deploy_001"

# Check metrics (if available)
curl http://localhost:9090/metrics
```

---

## 📊 Pre-Production Sign-Off Matrix

| Area | Owner | Status | Comments |
|------|-------|--------|----------|
| Code Quality | Dev | ✅/❌ | |
| Security Review | Security | ✅/❌ | |
| Performance Test | QA | ✅/❌ | |
| Infrastructure | Ops | ✅/❌ | |
| Documentation | Tech Writer | ✅/❌ | |
| Compliance | Compliance | ✅/❌ | |

All must be ✅ before deployment

---

## 🚨 Rollback Plan

### If Production Issue Occurs

#### Immediate Actions (0-5 min)
1. [ ] Alert on-call engineer
2. [ ] Check if issue is WAY or external (Qdrant, OpenAI)
3. [ ] If WAY issue, roll back to previous version
4. [ ] Notify WUT team of status

#### Rollback Procedure
```bash
# Docker Compose rollback
docker-compose down
git checkout main  # or previous tag
docker-compose up -d

# Kubernetes rollback
kubectl rollout undo deployment/way-rag

# Manual rollback
systemctl stop way-rag
git checkout main
systemctl start way-rag
```

#### Investigation (After Rollback)
1. [ ] Gather logs from failed deployment
2. [ ] Identify root cause
3. [ ] Create fix
4. [ ] Test fix in staging
5. [ ] Re-deploy with fix

---

## ✅ Post-Production (First Week)

### Daily Checks
- [ ] Service uptime 100%
- [ ] No error spikes in logs
- [ ] Response times normal (< 1s average)
- [ ] Qdrant health check passes
- [ ] OpenAI API working normally

### Weekly Review
- [ ] Error logs reviewed
- [ ] Performance metrics reviewed
- [ ] Cost analysis (OpenAI API usage)
- [ ] User feedback collected
- [ ] Improvements identified

### 30-Day Review
- [ ] Uptime SLA met (target: 99.9%)
- [ ] Performance baseline confirmed
- [ ] No critical issues
- [ ] Ready for full scale

---

## 📝 Sign-Off

**Deployment Ready**: [ ] Yes / [ ] No

**Authorized By**: ________________  
**Date**: ________________  
**Version**: 1.0.0

---

**Document Version**: 1.0.0  
**Last Updated**: 2026-01-10  
**Owner**: DevOps Team
