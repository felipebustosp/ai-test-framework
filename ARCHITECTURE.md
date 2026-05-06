# AI Web Test Framework - Complete Guide

## 📋 Table of Contents
1. Architecture Overview
2. Tech Stack
3. Security Layers
4. DevOps Integration
5. Usage Examples
6. Deployment Guide

---

## 🏗️ Architecture Overview

```
┌────────────────────────────────────────────────────────────────────┐
│                    USER / CI/CD PIPELINE                           │
└────────────────┬───────────────────────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────────────────────┐
│          FastAPI REST API (api_server.py)                          │
│  ├─ POST /targets                                                  │
│  ├─ POST /test-runs                                                │
│  ├─ GET /test-runs/{run_id}                                        │
│  ├─ GET /metrics (Prometheus format)                               │
│  └─ GET /health (K8s liveness probe)                               │
└────────────────┬───────────────────────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────────────────────┐
│     AI Web Test Framework Orchestrator                             │
│  (ai_web_test_framework.py - AIWebTestFramework class)            │
└────────┬──────────┬──────────┬──────────┬──────────┬──────────────┘
         │          │          │          │          │
         ▼          ▼          ▼          ▼          ▼
    ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
    │ TEST   │ │ TEST   │ │SECURITY│ │PERFORM │ │REPORT  │
    │ GEN    │ │ EXEC   │ │ANALYSIS│ │ANALYSIS│ │AGENT   │
    │AGENT   │ │AGENT   │ │AGENT   │ │AGENT   │ │        │
    └───┬────┘ └───┬────┘ └───┬────┘ └───┬────┘ └───┬────┘
        │          │          │          │          │
        └──────────┴──────────┴──────────┴──────────┘
                        │
                        ▼
        ┌───────────────────────────────┐
        │   Claude API (claude-opus)    │
        │  - Generación de tests        │
        │  - Análisis de vulnerabilities│
        │  - Sugerencias de mejora      │
        └───────────────────────────────┘
```

---

## 🛠️ Tech Stack

### Core Framework
- **Language**: Python 3.11+
- **HTTP Testing**: `httpx` (async HTTP client)
- **Web Testing**: Playwright (optional, para navegadores)
- **API**: FastAPI + Uvicorn
- **AI Engine**: Anthropic Claude API (Opus 4)

### Database & Storage
- **Persistence**: SQLite (single file, no dependencies)
- **Metrics**: Prometheus text format export
- **Logs**: JSON Lines format (for analysis)

### DevOps & Monitoring
- **Containerization**: Docker + Docker Compose
- **Orchestration**: Kubernetes-ready (health checks, metrics)
- **CI/CD**: GitHub Actions
- **Monitoring**: Prometheus + Grafana
- **Registry**: GitHub Container Registry (ghcr.io)

### Security Scanning
- **Vulnerability scanning**: Trivy (container images)
- **SAST**: Bandit (Python static analysis)
- **Secret detection**: Trufflehog
- **Dependency check**: Built-in OWASP Top 10 detection

---

## 🔐 Security Layers

### 1. **Input Validation**
```python
# Pydantic models validate all inputs
class TestTargetRequest(BaseModel):
    name: str = Field(..., description="...")
    url: str = Field(..., description="...")
    # Validates schema, types, required fields
```

### 2. **API Authentication (Future)**
```python
# Implementar JWT/OAuth2
from fastapi.security import HTTPBearer
security = HTTPBearer()

@app.post("/test-runs")
async def start_test_run(request: TestRunRequest, credentials: HTTPAuthCredentials = Depends(security)):
    verify_token(credentials.credentials)
```

### 3. **Test Execution Sandbox**
- Tests se ejecutan contra URLs específicas (no ejecución local de código)
- Timeout enforcement para evitar infinite loops
- Request size limits

### 4. **Sensitive Data Detection**
- Detección automática de passwords, API keys, credit cards en responses
- Redacción de credentials en logs
- SSL/TLS enforcement (opcional)

### 5. **OWASP Top 10 Coverage**
```python
SecurityCategory(Enum):
    INJECTION = "injection"              # SQL, command, NoSQL
    BROKEN_AUTH = "broken_auth"          # JWT bypass, session hijacking
    SENSITIVE_DATA = "sensitive_data"    # Data exposure, encryption
    XXES = "xxes"                        # XML External Entity
    BROKEN_ACCESS = "broken_access"      # IDOR, privilege escalation
    MISCONFIG = "misconfig"              # Default creds, headers
    XSS = "xss"                          # Cross-site scripting
    CSRF = "csrf"                        # Cross-site request forgery
    DESERIALIZATION = "deserialization"  # Insecure deserialization
    COMPONENTS = "components"            # Vulnerable dependencies
    RATE_LIMITING = "rate_limiting"      # DoS protection
    API_EXPOSURE = "api_exposure"        # Unintended disclosure
```

---

## 📊 DevOps Integration

### Prometheus Metrics Exported
```
ai_test_framework_total_tests{run_id}
ai_test_framework_passed_tests{run_id}
ai_test_framework_failed_tests{run_id}
ai_test_framework_security_issues{run_id}
ai_test_framework_response_time_ms{run_id,quantile="0.95"}
```

### Health Check (K8s Liveness)
```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }
```

### Environment Variables
```bash
ANTHROPIC_API_KEY=sk-...           # Claude API key
APP_HOST=0.0.0.0                    # FastAPI host
APP_PORT=8000                       # FastAPI port
SLACK_WEBHOOK_URL=https://...       # Slack notifications
DATABASE_URL=sqlite:////data/test... # Database path
```

### Docker Compose Stack
```yaml
services:
  api:           # AI Test Framework API
  prometheus:    # Metrics collection
  grafana:       # Visualization dashboard
```

---

## 💡 Usage Examples

### 1. **Create a Test Target (REST API)**
```bash
curl -X POST http://localhost:8000/targets \
  -H "Content-Type: application/json" \
  -d '{
    "name": "GitHub API",
    "url": "https://api.github.com",
    "target_type": "rest_api",
    "environment": "prod"
  }'
```

### 2. **Start a Test Run**
```bash
curl -X POST http://localhost:8000/test-runs \
  -H "Content-Type: application/json" \
  -d '{
    "target_name": "GitHub API",
    "test_types": ["functional", "security"],
    "include_performance": true
  }'

# Response:
# {
#   "run_id": "run_abc12345",
#   "status": "pending",
#   "created_at": "2024-01-15T10:30:00Z"
# }
```

### 3. **Monitor Test Execution**
```bash
curl http://localhost:8000/test-runs/run_abc12345

# Response:
# {
#   "run_id": "run_abc12345",
#   "target_name": "GitHub API",
#   "status": "completed",
#   "total_tests": 12,
#   "passed": 11,
#   "failed": 1,
#   "security_issues": 3
# }
```

### 4. **Get Security Findings**
```bash
curl http://localhost:8000/test-runs/run_abc12345/findings

# Response:
# {
#   "findings": [
#     {
#       "id": "sec_xyz789",
#       "title": "Missing Content-Security-Policy Header",
#       "category": "misconfig",
#       "severity": "medium",
#       "cwe_id": "CWE-693",
#       "remediation": "Add CSP header to responses"
#     }
#   ]
# }
```

### 5. **Export Prometheus Metrics**
```bash
curl http://localhost:8000/metrics

# Output:
# ai_test_framework_total_tests{run_id="run_abc12345"} 12
# ai_test_framework_passed_tests{run_id="run_abc12345"} 11
# ai_test_framework_failed_tests{run_id="run_abc12345"} 1
# ai_test_framework_security_issues{run_id="run_abc12345"} 3
# ai_test_framework_response_time_ms{run_id="run_abc12345",quantile="0.95"} 245.5
```

---

## 🚀 Deployment Guide

### Local Development
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set API key
export ANTHROPIC_API_KEY=sk-...

# 3. Start with Docker Compose
docker-compose up

# 4. API available at http://localhost:8000
# 5. Grafana available at http://localhost:3000
# 6. Prometheus available at http://localhost:9090
```

### Docker Single Container
```bash
docker build -t ai-test-framework .

docker run \
  -e ANTHROPIC_API_KEY=sk-... \
  -p 8000:8000 \
  -v test-data:/data \
  ai-test-framework
```

### Kubernetes Deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-test-framework
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ai-test-framework
  template:
    metadata:
      labels:
        app: ai-test-framework
    spec:
      containers:
      - name: api
        image: ghcr.io/your-org/ai-test-framework:latest
        ports:
        - containerPort: 8000
        env:
        - name: ANTHROPIC_API_KEY
          valueFrom:
            secretKeyRef:
              name: anthropic-secret
              key: api-key
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 40
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
        volumeMounts:
        - name: test-data
          mountPath: /data
      volumes:
      - name: test-data
        persistentVolumeClaim:
          claimName: test-data-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: ai-test-framework
spec:
  selector:
    app: ai-test-framework
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

### GitHub Actions CI/CD
```bash
# Push to main branch triggers:
# 1. Security scanning (Trivy, Bandit, Trufflehog)
# 2. Linting (Black, Flake8, Pylint)
# 3. Unit tests with coverage
# 4. Integration tests
# 5. Container build & push to GHCR
# 6. Deploy to K8s (production only)
```

---

## 🎯 Real-World Example: ZeroFox Internal API

### Scenario
Testing ZeroFox's internal threat detection API with:
- Functional tests (happy path, error cases)
- Security tests (injection, auth bypass, rate limiting)
- Performance tests (under load)

### Commands
```bash
# 1. Create target
curl -X POST http://localhost:8000/targets \
  -H "Content-Type: application/json" \
  -d '{
    "name": "ZeroFox Threat API",
    "url": "https://api.internal.zerofox.com/v1",
    "target_type": "rest_api",
    "auth_type": "bearer",
    "auth_token": "sk-internal-token-...",
    "environment": "prod"
  }'

# 2. Run test suite
curl -X POST http://localhost:8000/test-runs \
  -H "Content-Type: application/json" \
  -d '{
    "target_name": "ZeroFox Threat API",
    "test_types": ["functional", "security", "performance"]
  }'

# 3. Monitor results
curl http://localhost:8000/test-runs/run_xyz123

# 4. Get security findings (look for OWASP Top 10)
curl http://localhost:8000/test-runs/run_xyz123/findings

# 5. Export to Prometheus for alerting
curl http://localhost:8000/metrics >> /etc/prometheus/targets.txt

# 6. Slack notification
curl -X POST http://localhost:8000/webhooks/slack?run_id=run_xyz123
```

---

## 🔄 Future Extensions

### Phase 2
- [ ] GraphQL query generation and testing
- [ ] WebSocket endpoint testing
- [ ] Webhook payload validation
- [ ] Load testing with locust integration

### Phase 3
- [ ] Vision-based UI testing (Playwright + Claude vision)
- [ ] ML-based flakiness prediction
- [ ] Multi-environment testing orchestration
- [ ] Custom compliance rules (SOC2, HIPAA, GDPR)

### Phase 4
- [ ] Federated agent network (distributed testing)
- [ ] Self-healing test cases
- [ ] Test case versioning & regression detection
- [ ] Browser automation with real devices

---

## 📞 Support & Contributing

This framework is designed for:
- QA Engineers automating API testing
- Security engineers looking for OWASP compliance
- DevOps teams integrating testing in CI/CD
- Platform teams building internal testing infrastructure

For issues and PRs: https://github.com/your-org/ai-test-framework
