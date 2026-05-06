# 🤖 AI Web Test Framework

**Multi-agent system for API & Web testing with OWASP security scanning, DevOps integration, and AI-powered test generation.**

![Python 3.11+](https://img.shields.io/badge/Python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green)
![Claude API](https://img.shields.io/badge/Claude-API-blueviolet)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow)

---

## 🎯 Overview

**The Problem:** Testing APIs and web apps requires:
- Writing test cases manually (time-consuming)
- Security knowledge (OWASP, CWE coverage)
- DevOps integration (Prometheus, Grafana, K8s)
- Continuous maintenance as APIs change

**The Solution:** AI agents that:
1. **Generate** functional + security tests automatically from API endpoints
2. **Execute** tests in parallel with real HTTP requests
3. **Detect** vulnerabilities (OWASP Top 10, misconfigurations)
4. **Analyze** performance (response times, bottlenecks)
5. **Report** with actionable findings + DevOps metrics

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Docker & Docker Compose (optional, for containerized setup)
- Anthropic API key (get it from https://console.anthropic.com)

### 1. Local Installation

```bash
# Clone repo
git clone https://github.com/your-org/ai-test-framework.git
cd ai-test-framework

# Install dependencies
pip install -r requirements.txt

# Set API key
export ANTHROPIC_API_KEY=sk-...

# Run example
python example_usage.py
```

### 2. Docker Compose (Recommended)

```bash
# Start full stack with API + Prometheus + Grafana
docker-compose up

# In another terminal:
curl http://localhost:8000/health
```

Access:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Grafana**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090

### 3. Create Your First Test Target

```bash
curl -X POST http://localhost:8000/targets \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My API",
    "url": "https://api.example.com",
    "target_type": "rest_api",
    "environment": "staging"
  }'
```

### 4. Run Tests

```bash
curl -X POST http://localhost:8000/test-runs \
  -H "Content-Type: application/json" \
  -d '{
    "target_name": "My API",
    "test_types": ["functional", "security"]
  }'

# Get results
curl http://localhost:8000/test-runs/run_xyz123
```

---

## 📚 Core Components

```
┌─────────────────────────────────────────────┐
│  AI Web Test Framework                      │
├─────────────────────────────────────────────┤
│                                             │
│  5 Specialized AI Agents:                  │
│  ┌─────────────────────────────────────┐   │
│  │ 1. Test Generation Agent            │   │
│  │    Generates test cases from URLs   │   │
│  ├─────────────────────────────────────┤   │
│  │ 2. Test Execution Agent             │   │
│  │    Runs tests with httpx (async)    │   │
│  ├─────────────────────────────────────┤   │
│  │ 3. Security Analysis Agent          │   │
│  │    Detects OWASP Top 10 vulns       │   │
│  ├─────────────────────────────────────┤   │
│  │ 4. Performance Agent                │   │
│  │    Measures response times, p95/p99 │   │
│  ├─────────────────────────────────────┤   │
│  │ 5. Reporting Agent                  │   │
│  │    Generates reports, exports to    │   │
│  │    Prometheus, Slack, etc.          │   │
│  └─────────────────────────────────────┘   │
│                                             │
│  All powered by Claude API (Opus 4)        │
│                                             │
└─────────────────────────────────────────────┘
```

### Key Features

| Feature | Description |
|---------|-------------|
| **Test Generation** | AI creates functional + security test cases |
| **API Testing** | REST APIs, GraphQL, webhooks |
| **Web Testing** | Page loads, forms, navigation (via Playwright) |
| **Security Scanning** | Detects OWASP Top 10, missing headers, injection attacks |
| **Performance Analysis** | Response times, P95/P99 latencies, content size |
| **DevOps Integration** | Prometheus metrics, Grafana dashboards, K8s ready |
| **CI/CD Ready** | GitHub Actions workflows, Docker, automation |
| **Findings Management** | Track vulnerabilities, generate reports |

---

## 🔐 Security Coverage

### OWASP Top 10 Detection
- ✅ **Injection** (SQL, Command, NoSQL)
- ✅ **Broken Authentication** (JWT bypass, session hijacking)
- ✅ **Sensitive Data Exposure** (credentials, API keys in responses)
- ✅ **XML External Entity (XXE)**
- ✅ **Broken Access Control** (IDOR, privilege escalation)
- ✅ **Security Misconfiguration** (missing headers, default creds)
- ✅ **Cross-Site Scripting (XSS)**
- ✅ **Cross-Site Request Forgery (CSRF)**
- ✅ **Using Components with Known Vulnerabilities**
- ✅ **Insufficient Logging & Monitoring**

### Plus:
- Rate limiting / DoS protection
- API exposure detection
- Sensitive header validation
- Credential leakage scanning

---

## 📖 Usage Examples

### Example 1: Test GitHub API

```python
from ai_web_test_framework import AIWebTestFramework, TestTarget, TestTarget as TargetType

framework = AIWebTestFramework()

target = TestTarget(
    name="GitHub API",
    url="https://api.github.com",
    target_type=TargetType.REST_API,
    environment="prod"
)

# Run full pipeline: generate → execute → analyze → report
result = await framework.run_full_pipeline(
    target,
    test_types=["functional", "security"]
)
```

### Example 2: API with Authentication

```bash
curl -X POST http://localhost:8000/targets \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Internal Threat API",
    "url": "https://api.internal.example.com/v1",
    "target_type": "rest_api",
    "auth_type": "bearer",
    "auth_token": "sk-...",
    "environment": "prod"
  }'

curl -X POST http://localhost:8000/test-runs \
  -H "Content-Type: application/json" \
  -d '{
    "target_name": "Internal Threat API",
    "test_types": ["functional", "security"]
  }'
```

### Example 3: Monitor with Prometheus

```bash
# Get metrics in Prometheus format
curl http://localhost:8000/metrics

# Output:
# ai_test_framework_total_tests{run_id="run_xyz"} 12
# ai_test_framework_passed_tests{run_id="run_xyz"} 11
# ai_test_framework_failed_tests{run_id="run_xyz"} 1
# ai_test_framework_security_issues{run_id="run_xyz"} 3
# ai_test_framework_response_time_ms{run_id="run_xyz",quantile="0.95"} 245.5
```

---

## 📊 API Endpoints

### Targets Management
```
POST   /targets                 Create new test target
GET    /targets                 List all targets
```

### Test Execution
```
POST   /test-runs               Start new test run
GET    /test-runs/{run_id}      Get test run status
GET    /test-runs/{run_id}/findings   Get security findings
GET    /test-runs/{run_id}/report     Get full report
```

### Monitoring
```
GET    /health                  Health check (K8s liveness)
GET    /metrics                 Prometheus metrics
```

### Webhooks
```
POST   /webhooks/slack          Send results to Slack
```

---

## 🐳 Docker Deployment

### Single Container
```bash
docker build -t ai-test-framework .

docker run \
  -e ANTHROPIC_API_KEY=sk-... \
  -p 8000:8000 \
  -v test-data:/data \
  ai-test-framework
```

### Docker Compose (Full Stack)
```bash
docker-compose up
# API + Prometheus + Grafana ready to go
```

### Kubernetes
```bash
# Create secret
kubectl create secret generic anthropic-secret \
  --from-literal=api-key=sk-...

# Deploy
kubectl apply -f k8s/deployment.yaml
kubectl port-forward svc/ai-test-framework 8000:80
```

---

## 🚀 CI/CD Integration

### GitHub Actions
Push to main branch triggers:
1. ✅ Security scanning (Trivy, Bandit, Trufflehog)
2. ✅ Linting (Black, Flake8, Pylint)
3. ✅ Unit tests with coverage
4. ✅ Container build & push
5. ✅ Deploy to K8s

See `.github/workflows/ci_cd.yml`

### GitLab CI
```yaml
test:
  script:
    - pytest tests/ --cov
    - python -m flake8 .

build:
  script:
    - docker build -t ai-test-framework .
    - docker push registry.gitlab.com/...
```

---

## 📈 Real-World Example: ZeroFox Integration

```bash
# 1. Create target for ZeroFox API
curl -X POST http://localhost:8000/targets \
  -d '{
    "name": "ZeroFox Threat Detection",
    "url": "https://api.zerofox.com/v1",
    "target_type": "rest_api",
    "auth_type": "bearer",
    "auth_token": "...",
    "environment": "prod"
  }'

# 2. Run tests
curl -X POST http://localhost:8000/test-runs \
  -d '{
    "target_name": "ZeroFox Threat Detection",
    "test_types": ["functional", "security", "performance"]
  }'

# 3. View findings
curl http://localhost:8000/test-runs/run_xyz/findings

# 4. Export to Prometheus for alerting
curl http://localhost:8000/metrics | \
  curl -X POST --data-binary @- http://pushgateway:9091/metrics/job/zerofox_tests
```

---

## 🔧 Configuration

### Environment Variables
```bash
ANTHROPIC_API_KEY=sk-...           # Required: Claude API key
APP_HOST=0.0.0.0                    # API host (default: 0.0.0.0)
APP_PORT=8000                       # API port (default: 8000)
DATABASE_URL=sqlite:////data/db     # Database path
SLACK_WEBHOOK_URL=https://...       # Optional: Slack notifications
```

### Security Settings
- Request timeout: 30s (configurable per target)
- Max response body logged: 1000 chars (prevents data leaks)
- HTTPS enforced for production targets
- No credentials logged (redacted automatically)

---

## 🎓 Learn More

- **Architecture**: See [ARCHITECTURE.md](./ARCHITECTURE.md)
- **Examples**: See [example_usage.py](./example_usage.py)
- **API Docs**: Run server and visit `/docs`
- **Security Model**: See [SECURITY.md](./SECURITY.md)

---

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repo
2. Create a feature branch
3. Write tests
4. Submit a PR

---

## 📝 License

MIT - see LICENSE file

---

## 🆘 Support

- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions
- **Security Bugs**: security@example.com

---

## 🎯 Roadmap

### Phase 1 (Current) ✅
- ✅ REST API testing
- ✅ Security scanning (OWASP)
- ✅ Performance analysis
- ✅ FastAPI server
- ✅ Docker deployment
- ✅ Prometheus metrics

### Phase 2 (Q2 2024)
- [ ] GraphQL query generation
- [ ] WebSocket testing
- [ ] Webhook validation
- [ ] Load testing (locust integration)

### Phase 3 (Q3 2024)
- [ ] Vision-based UI testing (Claude vision)
- [ ] Multi-environment orchestration
- [ ] Custom compliance rules (SOC2, HIPAA, GDPR)
- [ ] Self-healing test cases

### Phase 4 (Q4 2024)
- [ ] Distributed agent network
- [ ] ML-based flakiness prediction
- [ ] Test case versioning
- [ ] Real device browser automation

---

## 🙌 Acknowledgments

Built with:
- [Anthropic Claude](https://www.anthropic.com)
- [FastAPI](https://fastapi.tiangolo.com)
- [Playwright](https://playwright.dev)
- [httpx](https://www.python-httpx.org)
- Open source community

---

**Made with ❤️ for QA Engineers, Security Researchers, and DevOps Teams**
