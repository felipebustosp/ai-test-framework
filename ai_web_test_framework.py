"""
AI-Powered Web/API Test Framework with DevOps & Security Layer
Multi-agent system for testing web APIs, pages, and detecting vulnerabilities
"""

import json
import os
import asyncio
import hashlib
import re
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict, field
from typing import Optional, List, Dict, Any
from enum import Enum
from abc import ABC, abstractmethod
import base64

from anthropic import Anthropic

# ============================================================================
# ENUMS & TYPES
# ============================================================================

class TestTarget(Enum):
    """Tipo de target a testear"""
    REST_API = "rest_api"
    GRAPHQL_API = "graphql_api"
    WEB_PAGE = "web_page"
    WEB_APP = "web_app"
    WEBHOOK = "webhook"

class SeverityLevel(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

class SecurityCategory(Enum):
    """OWASP Top 10 + más"""
    INJECTION = "injection"  # SQL, Command, NoSQL
    BROKEN_AUTH = "broken_auth"  # JWT, session, bypass
    SENSITIVE_DATA = "sensitive_data"  # Exposure, encryption
    XXES = "xxes"  # XML External Entity
    BROKEN_ACCESS = "broken_access"  # IDOR, privilege escalation
    MISCONFIG = "misconfig"  # Default creds, exposed endpoints
    XSS = "xss"  # Cross-site scripting
    CSRF = "csrf"  # Cross-site request forgery
    DESERIALIZATION = "deserialization"  # Insecure deserialization
    COMPONENTS = "components"  # Vulnerable dependencies
    RATE_LIMITING = "rate_limiting"  # DoS, brute force
    API_EXPOSURE = "api_exposure"  # Unintended API disclosure

# ============================================================================
# DATA MODELS
# ============================================================================

@dataclass
class TestTarget:
    """Define qué estamos testeando"""
    name: str
    url: str
    target_type: TestTarget
    auth_type: Optional[str] = None  # "bearer", "api_key", "oauth2", "basic"
    auth_token: Optional[str] = None
    headers: Dict[str, str] = field(default_factory=dict)
    request_timeout: int = 30
    environment: str = "staging"  # staging | prod
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class TestCase:
    """Caso de prueba generado por AI"""
    id: str
    name: str
    description: str
    target_id: str
    test_type: str  # "functional", "security", "performance", "integration"
    http_method: Optional[str] = None  # GET, POST, etc.
    endpoint: Optional[str] = None
    payload: Optional[Dict[str, Any]] = None
    expected_status: Optional[int] = None
    expected_body_pattern: Optional[str] = None  # regex
    assertions: List[Dict[str, str]] = field(default_factory=list)
    security_checks: List[str] = field(default_factory=list)  # OWASP categories
    test_code: Optional[str] = None  # Python/JavaScript para ejecución
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class TestExecution:
    """Resultado de una ejecución de test"""
    test_id: str
    status: str  # "passed", "failed", "error", "timeout"
    response_code: Optional[int] = None
    response_body: Optional[str] = None
    response_headers: Dict[str, str] = field(default_factory=dict)
    duration_ms: float = 0.0
    error_message: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class SecurityFinding:
    """Vulnerabilidad o issue de seguridad detectado"""
    id: str
    test_id: str
    target_id: str
    category: SecurityCategory
    severity: SeverityLevel
    title: str
    description: str
    evidence: Dict[str, Any]  # request, response, payload, etc.
    remediation: str
    cwe_id: Optional[str] = None  # CWE reference
    owasp_top_10: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class PerformanceMetric:
    """Métricas de rendimiento de test"""
    test_id: str
    response_time_ms: float
    content_size_bytes: int
    dns_time_ms: Optional[float] = None
    ttfb_ms: Optional[float] = None  # Time to first byte
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class DevOpsMetric:
    """Métricas para monitoreo en producción"""
    test_run_id: str
    total_tests: int
    passed: int
    failed: int
    security_issues: int
    avg_response_time_ms: float
    p95_response_time_ms: float
    p99_response_time_ms: float
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

# ============================================================================
# BASE AGENT
# ============================================================================

class BaseAgent(ABC):
    """Abstract base para todos los agents"""
    def __init__(self, client: Anthropic, model: str = "claude-opus-4-20250805"):
        self.client = client
        self.model = model
        self.conversation_history = []
    
    def add_message(self, role: str, content: str):
        self.conversation_history.append({"role": role, "content": content})
    
    def get_response(self, user_message: str, system_prompt: str = "") -> str:
        self.add_message("user", user_message)
        
        messages = self.conversation_history
        if system_prompt:
            messages = [{"role": "user", "content": system_prompt}] + messages
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=2000,
            messages=messages
        )
        
        content = response.content[0].text
        self.add_message("assistant", content)
        return content
    
    def parse_json_response(self, response: str) -> Dict[str, Any]:
        """Intenta parsear JSON de la respuesta, limpiando markdown si es necesario"""
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            cleaned = response.replace("```json", "").replace("```", "").strip()
            return json.loads(cleaned)

# ============================================================================
# AGENT 1: TEST GENERATION AGENT
# ============================================================================

class TestGenerationAgent(BaseAgent):
    """
    Genera test cases basado en:
    - Endpoint/URL del target
    - Documentación (si la hay)
    - Tipo de test requerido
    """
    
    def generate_tests(self, target: TestTarget, test_type: str = "functional") -> List[TestCase]:
        """
        Genera test cases para un target (API endpoint o página web)
        test_type: "functional", "security", "performance", "integration"
        """
        print(f"\n🔧 TEST GENERATION AGENT: {target.name}")
        print(f"   Type: {test_type} | Target: {target.target_type.value}")
        
        target_description = self._describe_target(target)
        
        prompt = f"""
Eres un QA automation engineer experto en testing de APIs y aplicaciones web.
Genera casos de prueba para:

TARGET: {target.name}
URL: {target.url}
TYPE: {target.target_type.value}
ENVIRONMENT: {target.environment}

{target_description}

INSTRUCCIONES:
1. Genera 4-6 test cases de tipo '{test_type}'
2. Si es REST API: incluye GET, POST, DELETE variados
3. Si es WEB_PAGE: incluye navegación, formularios, validaciones
4. Si es SECURITY: incluye inyección, auth bypass, IDOR, XSS, etc.
5. Incluye edge cases y happy paths

RESPONDE SOLO CON JSON VÁLIDO (sin markdown backticks):
[
  {{
    "name": "test_descriptivo",
    "description": "Qué prueba este test",
    "http_method": "GET|POST|PUT|DELETE|PATCH",
    "endpoint": "/api/endpoint or page route",
    "payload": {{"key": "value"}} o null,
    "expected_status": 200,
    "expected_body_pattern": "regex o null",
    "assertions": [
      {{"type": "status_code", "value": "200"}},
      {{"type": "response_time", "value": "<1000"}},
      {{"type": "body_contains", "value": "expected_string"}}
    ],
    "security_checks": ["injection", "xss", "auth"],
    "test_type": "{test_type}"
  }}
]
        """
        
        response = self.get_response(prompt, system_prompt="Eres un experto en QA automation.")
        
        try:
            tests_data = self.parse_json_response(response)
        except json.JSONDecodeError as e:
            print(f"   ❌ Error parsing JSON: {e}")
            return []
        
        test_cases = []
        for i, test_data in enumerate(tests_data):
            test_case = TestCase(
                id=f"test_{hashlib.md5(f'{target.name}_{i}_{datetime.now().isoformat()}'.encode()).hexdigest()[:8]}",
                name=test_data.get("name", f"test_{i}"),
                description=test_data.get("description", ""),
                target_id=target.name,
                test_type=test_data.get("test_type", test_type),
                http_method=test_data.get("http_method"),
                endpoint=test_data.get("endpoint"),
                payload=test_data.get("payload"),
                expected_status=test_data.get("expected_status"),
                expected_body_pattern=test_data.get("expected_body_pattern"),
                assertions=test_data.get("assertions", []),
                security_checks=test_data.get("security_checks", [])
            )
            test_cases.append(test_case)
            print(f"   ✓ {test_case.name}")
        
        return test_cases
    
    def _describe_target(self, target: TestTarget) -> str:
        """Genera descripción del target basado en tipo"""
        if target.target_type == TestTarget.REST_API:
            return "Este es un REST API. Incluye endpoints comunes: GET /users, POST /users, GET /users/{id}, DELETE /users/{id}"
        elif target.target_type == TestTarget.WEB_PAGE:
            return "Esta es una página web. Prueba navegación, formularios, validación de inputs, autenticación si aplica."
        else:
            return "Target tipo: " + target.target_type.value

# ============================================================================
# AGENT 2: TEST EXECUTION AGENT (con Playwright/httpx)
# ============================================================================

class TestExecutionAgent(BaseAgent):
    """
    Ejecuta tests contra APIs y páginas web reales
    Captura responses, tiempos, errores
    """
    
    async def execute_test(self, test: TestCase, target: TestTarget) -> TestExecution:
        """Ejecuta un test individual"""
        import httpx
        
        try:
            # Construye URL completa
            url = target.url.rstrip('/') + (test.endpoint or '')
            
            # Headers con autenticación si aplica
            headers = target.headers.copy()
            if target.auth_type == "bearer" and target.auth_token:
                headers["Authorization"] = f"Bearer {target.auth_token}"
            elif target.auth_type == "api_key" and target.auth_token:
                headers["X-API-Key"] = target.auth_token
            
            headers["User-Agent"] = "AITestFramework/1.0"
            
            # Ejecuta request
            async with httpx.AsyncClient(timeout=target.request_timeout) as client:
                if test.http_method == "GET":
                    response = await client.get(url, headers=headers)
                elif test.http_method == "POST":
                    response = await client.post(url, json=test.payload, headers=headers)
                elif test.http_method == "PUT":
                    response = await client.put(url, json=test.payload, headers=headers)
                elif test.http_method == "DELETE":
                    response = await client.delete(url, headers=headers)
                else:
                    response = await client.get(url, headers=headers)
                
                execution = TestExecution(
                    test_id=test.id,
                    status="passed" if response.status_code == test.expected_status else "failed",
                    response_code=response.status_code,
                    response_body=response.text[:1000],  # Primeros 1000 chars
                    response_headers=dict(response.headers),
                    duration_ms=response.elapsed.total_seconds() * 1000,
                )
                
                return execution
        
        except asyncio.TimeoutError:
            return TestExecution(
                test_id=test.id,
                status="timeout",
                error_message=f"Request timeout after {target.request_timeout}s"
            )
        except Exception as e:
            return TestExecution(
                test_id=test.id,
                status="error",
                error_message=str(e)
            )
    
    async def execute_tests(self, tests: List[TestCase], target: TestTarget) -> List[TestExecution]:
        """Ejecuta múltiples tests en paralelo"""
        print(f"\n🚀 EXECUTION AGENT: Ejecutando {len(tests)} tests contra {target.name}")
        
        tasks = [self.execute_test(test, target) for test in tests]
        results = await asyncio.gather(*tasks)
        
        for result in results:
            status_icon = "✓" if result.status == "passed" else "✗"
            print(f"   {status_icon} {result.test_id}: {result.status} ({result.duration_ms:.0f}ms)")
        
        return results

# ============================================================================
# AGENT 3: SECURITY ANALYSIS AGENT
# ============================================================================

class SecurityAnalysisAgent(BaseAgent):
    """
    Analiza responses en busca de vulnerabilidades
    OWASP Top 10, ASVS, y más
    """
    
    def analyze_findings(self, test: TestCase, execution: TestExecution, 
                        target: TestTarget) -> List[SecurityFinding]:
        """Analiza un test execution en busca de security issues"""
        
        findings = []
        
        # 1. Análisis básico local (no requiere AI)
        findings.extend(self._static_analysis(test, execution, target))
        
        # 2. Análisis con AI para patrones más complejos
        if execution.response_body:
            findings.extend(self._ai_analysis(test, execution, target))
        
        return findings
    
    def _static_analysis(self, test: TestCase, execution: TestExecution,
                        target: TestTarget) -> List[SecurityFinding]:
        """Análisis de seguridad sin IA (patterns, headers, etc.)"""
        findings = []
        
        if not execution.response_headers:
            return findings
        
        headers = {k.lower(): v for k, v in execution.response_headers.items()}
        
        # Missing security headers
        security_headers = {
            "strict-transport-security": "HSTS",
            "x-frame-options": "Clickjacking protection",
            "x-content-type-options": "MIME sniffing",
            "content-security-policy": "XSS protection",
            "x-xss-protection": "XSS protection (legacy)"
        }
        
        for header, description in security_headers.items():
            if header not in headers:
                findings.append(SecurityFinding(
                    id=f"sec_{hashlib.md5(f'{header}_{test.id}'.encode()).hexdigest()[:8]}",
                    test_id=test.id,
                    target_id=target.name,
                    category=SecurityCategory.MISCONFIG,
                    severity=SeverityLevel.MEDIUM,
                    title=f"Missing {header.upper()}",
                    description=f"{description} header not found. {header} helps protect against certain attacks.",
                    evidence={"missing_header": header},
                    remediation=f"Add {header} header to HTTP responses",
                    cwe_id="CWE-693"
                ))
        
        # Server header disclosure
        if "server" in headers:
            findings.append(SecurityFinding(
                id=f"sec_{hashlib.md5(f'server_{test.id}'.encode()).hexdigest()[:8]}",
                test_id=test.id,
                target_id=target.name,
                category=SecurityCategory.MISCONFIG,
                severity=SeverityLevel.LOW,
                title="Server Header Disclosure",
                description="Server identifies itself in response. Can aid attackers in reconnaissance.",
                evidence={"server_header": headers["server"]},
                remediation="Remove or obfuscate Server header",
                cwe_id="CWE-200"
            ))
        
        # Sensitive data in response
        if execution.response_body:
            sensitive_patterns = {
                r"password\s*[:=]\s*['\"]?[^'\"]+['\"]?": "Potential password leak",
                r"api[_-]?key\s*[:=]": "Potential API key leak",
                r"token\s*[:=]": "Potential token leak",
                r"\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}": "Potential credit card",
            }
            
            for pattern, description in sensitive_patterns.items():
                if re.search(pattern, execution.response_body, re.IGNORECASE):
                    findings.append(SecurityFinding(
                        id=f"sec_{hashlib.md5(f'{pattern}_{test.id}'.encode()).hexdigest()[:8]}",
                        test_id=test.id,
                        target_id=target.name,
                        category=SecurityCategory.SENSITIVE_DATA,
                        severity=SeverityLevel.HIGH,
                        title=description,
                        description=f"Response body may contain sensitive data: {description}",
                        evidence={"pattern_found": description},
                        remediation="Ensure sensitive data is never exposed in responses",
                        cwe_id="CWE-200"
                    ))
        
        return findings
    
    def _ai_analysis(self, test: TestCase, execution: TestExecution,
                     target: TestTarget) -> List[SecurityFinding]:
        """Análisis inteligente con Claude para vulnerabilidades más sutiles"""
        
        prompt = f"""
Eres un security researcher especializado en OWASP Top 10 y vulnerabilidades web.
Analiza esta respuesta de API para detectar vulnerabilidades de seguridad:

TEST: {test.name}
ENDPOINT: {test.endpoint}
METHOD: {test.http_method}
STATUS CODE: {execution.response_code}

RESPONSE BODY (primeros 500 chars):
{execution.response_body[:500] if execution.response_body else 'N/A'}

RESPONSE HEADERS:
{json.dumps(dict(execution.response_headers), indent=2)}

RESPONDE SOLO CON JSON (sin backticks):
{{
  "findings": [
    {{
      "category": "injection|broken_auth|sensitive_data|xxes|broken_access|misconfig|xss|csrf|deserialization|components|rate_limiting|api_exposure",
      "severity": "critical|high|medium|low|info",
      "title": "Título breve",
      "description": "Descripción detallada",
      "cwe_id": "CWE-XXX",
      "remediation": "Cómo arreglar"
    }}
  ]
}}

SÉ ESPECÍFICO. Solo reporta vulnerabilidades reales, no especulaciones.
        """
        
        response = self.get_response(prompt)
        
        try:
            data = self.parse_json_response(response)
        except:
            return []
        
        findings = []
        for finding_data in data.get("findings", []):
            finding = SecurityFinding(
                id=f"sec_{hashlib.md5(f'{finding_data.get(\"title\")}_{test.id}'.encode()).hexdigest()[:8]}",
                test_id=test.id,
                target_id=target.name,
                category=SecurityCategory[finding_data.get("category", "MISCONFIG").upper()],
                severity=SeverityLevel[finding_data.get("severity", "LOW").upper()],
                title=finding_data.get("title", ""),
                description=finding_data.get("description", ""),
                evidence={"response": execution.response_body[:200]},
                remediation=finding_data.get("remediation", ""),
                cwe_id=finding_data.get("cwe_id")
            )
            findings.append(finding)
        
        return findings

# ============================================================================
# AGENT 4: PERFORMANCE ANALYSIS AGENT
# ============================================================================

class PerformanceAnalysisAgent(BaseAgent):
    """
    Analiza performance de responses
    Detecta problemas de latencia, timeouts, tamaño de payload
    """
    
    def analyze_performance(self, test: TestCase, execution: TestExecution,
                          target: TestTarget) -> PerformanceMetric:
        """Analiza rendimiento de un test"""
        
        metric = PerformanceMetric(
            test_id=test.id,
            response_time_ms=execution.duration_ms,
            content_size_bytes=len(execution.response_body or "") * 2  # Aproximado (chars to bytes)
        )
        
        return metric
    
    def suggest_optimizations(self, metrics: List[PerformanceMetric]) -> Dict[str, Any]:
        """Sugiere optimizaciones basado en múltiples metrics"""
        
        avg_time = sum(m.response_time_ms for m in metrics) / len(metrics) if metrics else 0
        p95_time = sorted([m.response_time_ms for m in metrics])[int(len(metrics) * 0.95)] if metrics else 0
        
        print(f"\n⚡ PERFORMANCE ANALYSIS")
        print(f"   Avg response: {avg_time:.0f}ms")
        print(f"   P95 response: {p95_time:.0f}ms")
        
        suggestions = []
        if avg_time > 500:
            suggestions.append("Response times exceed 500ms. Consider optimizing database queries or adding caching.")
        if p95_time > 2000:
            suggestions.append("P95 is above 2s. Check for timeout-prone queries or endpoints.")
        
        return {
            "avg_response_time_ms": avg_time,
            "p95_response_time_ms": p95_time,
            "suggestions": suggestions
        }

# ============================================================================
# AGENT 5: REPORTING & DEVOPS AGENT
# ============================================================================

class ReportingAgent(BaseAgent):
    """
    Genera reportes ejecutivos
    Exporta a múltiples formatos: JSON, HTML, Slack, Prometheus
    """
    
    def generate_summary_report(self, target: TestTarget, tests: List[TestCase],
                               executions: List[TestExecution],
                               findings: List[SecurityFinding]) -> str:
        """Genera reporte ejecutivo"""
        
        passed = sum(1 for e in executions if e.status == "passed")
        failed = sum(1 for e in executions if e.status == "failed")
        errors = sum(1 for e in executions if e.status == "error")
        
        critical = sum(1 for f in findings if f.severity == SeverityLevel.CRITICAL)
        high = sum(1 for f in findings if f.severity == SeverityLevel.HIGH)
        medium = sum(1 for f in findings if f.severity == SeverityLevel.MEDIUM)
        
        avg_time = sum(e.duration_ms for e in executions) / len(executions) if executions else 0
        
        report = f"""
╔════════════════════════════════════════════════════════════════╗
║              TEST & SECURITY REPORT                            ║
║              {target.name:^56} ║
║              {datetime.now().strftime('%Y-%m-%d %H:%M:%S'):^56} ║
╚════════════════════════════════════════════════════════════════╝

📊 TEST RESULTS
  Total: {len(executions)} | Passed: {passed} ✓ | Failed: {failed} ✗ | Errors: {errors} ⚠
  Pass Rate: {passed/len(executions)*100:.1f}%
  Avg Response Time: {avg_time:.0f}ms

🔐 SECURITY FINDINGS
  Critical: {critical} 🔴 | High: {high} 🟠 | Medium: {medium} 🟡
  Total Issues: {len(findings)}
"""
        
        if critical > 0:
            report += f"\n⚠️  CRITICAL ISSUES FOUND - Review immediately!\n"
        
        if findings:
            report += f"\n📋 Top Findings:\n"
            for finding in findings[:5]:
                report += f"  • [{finding.severity.value.upper()}] {finding.title}\n"
                report += f"    Category: {finding.category.value}\n"
                report += f"    Remediation: {finding.remediation}\n\n"
        
        report += f"\n✅ Generated by AI Web Test Framework (DevOps Ready)\n"
        
        return report
    
    def export_devops_metrics(self, target: TestTarget, tests: List[TestCase],
                             executions: List[TestExecution],
                             findings: List[SecurityFinding]) -> DevOpsMetric:
        """Exporta métricas para Prometheus/monitoring"""
        
        passed = sum(1 for e in executions if e.status == "passed")
        failed = sum(1 for e in executions if e.status == "failed")
        critical = sum(1 for f in findings if f.severity == SeverityLevel.CRITICAL)
        
        times = [e.duration_ms for e in executions if e.duration_ms > 0]
        p95 = sorted(times)[int(len(times) * 0.95)] if times else 0
        p99 = sorted(times)[int(len(times) * 0.99)] if times else 0
        
        metric = DevOpsMetric(
            test_run_id=f"run_{datetime.now().timestamp()}",
            total_tests=len(executions),
            passed=passed,
            failed=failed,
            security_issues=len(findings),
            avg_response_time_ms=sum(times) / len(times) if times else 0,
            p95_response_time_ms=p95,
            p99_response_time_ms=p99
        )
        
        return metric
    
    def export_prometheus(self, metric: DevOpsMetric) -> str:
        """Exporta en formato Prometheus text format"""
        
        prometheus = f"""# HELP ai_test_framework_total_tests Total number of tests executed
# TYPE ai_test_framework_total_tests gauge
ai_test_framework_total_tests{{{metric.test_run_id}}} {metric.total_tests}

# HELP ai_test_framework_passed_tests Number of passed tests
# TYPE ai_test_framework_passed_tests gauge
ai_test_framework_passed_tests{{{metric.test_run_id}}} {metric.passed}

# HELP ai_test_framework_failed_tests Number of failed tests
# TYPE ai_test_framework_failed_tests gauge
ai_test_framework_failed_tests{{{metric.test_run_id}}} {metric.failed}

# HELP ai_test_framework_security_issues Number of security issues found
# TYPE ai_test_framework_security_issues gauge
ai_test_framework_security_issues{{{metric.test_run_id}}} {metric.security_issues}

# HELP ai_test_framework_response_time_ms Response time in milliseconds
# TYPE ai_test_framework_response_time_ms summary
ai_test_framework_response_time_ms{{{metric.test_run_id},quantile="0.5"}} {metric.avg_response_time_ms}
ai_test_framework_response_time_ms{{{metric.test_run_id},quantile="0.95"}} {metric.p95_response_time_ms}
ai_test_framework_response_time_ms{{{metric.test_run_id},quantile="0.99"}} {metric.p99_response_time_ms}
"""
        
        return prometheus

# ============================================================================
# ORCHESTRATOR
# ============================================================================

class AIWebTestFramework:
    """Orquestador principal que coordina todos los agents"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.client = Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))
        
        # Instancia agents
        self.test_gen = TestGenerationAgent(self.client)
        self.executor = TestExecutionAgent(self.client)
        self.security = SecurityAnalysisAgent(self.client)
        self.performance = PerformanceAnalysisAgent(self.client)
        self.reporter = ReportingAgent(self.client)
        
        # Database-like storage
        self.tests = {}
        self.executions = {}
        self.findings = {}
        self.metrics = {}
    
    async def run_full_pipeline(self, target: TestTarget, 
                               test_types: List[str] = ["functional", "security"]) -> Dict[str, Any]:
        """Pipeline completo: generar → ejecutar → analizar → reportar"""
        
        print(f"\n{'='*70}")
        print(f"🚀 AI WEB TEST FRAMEWORK - Full Pipeline")
        print(f"{'='*70}")
        print(f"Target: {target.name} | URL: {target.url}")
        print(f"Environment: {target.environment}")
        
        all_tests = []
        all_executions = []
        all_findings = []
        all_metrics = []
        
        # 1. Generate tests for each type
        for test_type in test_types:
            tests = self.test_gen.generate_tests(target, test_type)
            all_tests.extend(tests)
            for test in tests:
                self.tests[test.id] = test
        
        # 2. Execute tests
        all_executions = await self.executor.execute_tests(all_tests, target)
        for execution in all_executions:
            self.executions[execution.test_id] = execution
        
        # 3. Security analysis
        print(f"\n🔐 SECURITY ANALYSIS AGENT")
        for test in all_tests:
            execution = next((e for e in all_executions if e.test_id == test.id), None)
            if execution:
                findings = self.security.analyze_findings(test, execution, target)
                all_findings.extend(findings)
                for finding in findings:
                    self.findings[finding.id] = finding
                if findings:
                    for f in findings[:2]:  # Show top 2
                        print(f"   ⚠️  {f.title} [{f.severity.value}]")
        
        # 4. Performance analysis
        print(f"\n⚡ PERFORMANCE ANALYSIS AGENT")
        for test in all_tests:
            execution = next((e for e in all_executions if e.test_id == test.id), None)
            if execution:
                metric = self.performance.analyze_performance(test, execution, target)
                all_metrics.append(metric)
        
        perf_summary = self.performance.suggest_optimizations(all_metrics)
        
        # 5. Generate reports
        text_report = self.reporter.generate_summary_report(
            target, all_tests, all_executions, all_findings
        )
        print(text_report)
        
        devops_metric = self.reporter.export_devops_metrics(
            target, all_tests, all_executions, all_findings
        )
        prometheus_export = self.reporter.export_prometheus(devops_metric)
        
        return {
            "target": target,
            "tests": all_tests,
            "executions": all_executions,
            "findings": all_findings,
            "metrics": all_metrics,
            "devops_metric": devops_metric,
            "text_report": text_report,
            "prometheus_export": prometheus_export,
            "performance_summary": perf_summary
        }

# ============================================================================
# USAGE EXAMPLES
# ============================================================================

async def main():
    framework = AIWebTestFramework()
    
    # Example 1: Test a REST API
    api_target = TestTarget(
        name="GitHub API",
        url="https://api.github.com",
        target_type=TestTarget.REST_API,
        environment="prod"
    )
    
    # Example 2: Test a web app
    web_target = TestTarget(
        name="Example Web App",
        url="https://example.com",
        target_type=TestTarget.WEB_APP,
        environment="staging"
    )
    
    # Run pipeline
    result = await framework.run_full_pipeline(
        api_target,
        test_types=["functional", "security"]
    )
    
    # Guardar métricas para Prometheus
    prometheus_file = "/tmp/framework_metrics.txt"
    with open(prometheus_file, "w") as f:
        f.write(result["prometheus_export"])
    print(f"\n📁 Prometheus metrics saved to: {prometheus_file}")

if __name__ == "__main__":
    asyncio.run(main())
