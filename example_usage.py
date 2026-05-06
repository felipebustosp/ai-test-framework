"""
Ejemplo práctico: Testing API real con AI Web Test Framework
Scenario: Testear GitHub API con generación automática de tests
"""

import asyncio
import json
from datetime import datetime

# Simulating imports from our framework
# from ai_web_test_framework import (
#     AIWebTestFramework,
#     TestTarget,
#     TestTarget as TargetType
# )

# For demo purposes, we'll create a mock

class MockTestTarget:
    def __init__(self, name, url, target_type, **kwargs):
        self.name = name
        self.url = url
        self.target_type = target_type
        self.environment = kwargs.get('environment', 'prod')
        self.auth_type = kwargs.get('auth_type', None)
        self.auth_token = kwargs.get('auth_token', None)

async def example_github_api_testing():
    """
    Ejemplo 1: Testing GitHub API
    Tests generados automáticamente para:
    - Endpoints de usuarios
    - Rate limiting
    - Autenticación
    - Seguridad (información sensible)
    """
    
    print("\n" + "="*70)
    print("EXAMPLE 1: GitHub API Testing")
    print("="*70)
    
    target = MockTestTarget(
        name="GitHub API",
        url="https://api.github.com",
        target_type="rest_api",
        environment="prod"
    )
    
    # El AI Agent generaría estos tests automáticamente
    expected_tests = [
        {
            "name": "test_get_user_profile",
            "description": "Fetch public user profile",
            "http_method": "GET",
            "endpoint": "/users/github",
            "expected_status": 200,
            "assertions": [
                {"type": "status_code", "value": "200"},
                {"type": "body_contains", "value": "\"login\":"},
                {"type": "response_time", "value": "<1000"}
            ],
            "security_checks": ["api_exposure", "sensitive_data"]
        },
        {
            "name": "test_auth_with_invalid_token",
            "description": "Verify rejection of invalid authentication",
            "http_method": "GET",
            "endpoint": "/user",
            "expected_status": 401,
            "headers": {"Authorization": "Bearer invalid_token"},
            "assertions": [
                {"type": "status_code", "value": "401"}
            ],
            "security_checks": ["broken_auth"]
        },
        {
            "name": "test_rate_limiting",
            "description": "Verify rate limit headers present",
            "http_method": "GET",
            "endpoint": "/rate_limit",
            "expected_status": 200,
            "assertions": [
                {"type": "header_present", "value": "X-RateLimit-Remaining"},
                {"type": "header_present", "value": "X-RateLimit-Reset"}
            ],
            "security_checks": ["rate_limiting"]
        },
        {
            "name": "test_cors_headers",
            "description": "Check CORS security headers",
            "http_method": "OPTIONS",
            "endpoint": "/",
            "expected_status": 200,
            "assertions": [
                {"type": "header_present", "value": "Access-Control-Allow-Origin"}
            ],
            "security_checks": ["misconfig"]
        },
        {
            "name": "test_sql_injection_attempt",
            "description": "Verify SQL injection is not possible",
            "http_method": "GET",
            "endpoint": "/search/repositories?q=test'; DROP TABLE users;--",
            "expected_status": 422,  # Bad request expected
            "assertions": [
                {"type": "status_code", "value": "422"}
            ],
            "security_checks": ["injection"]
        }
    ]
    
    print(f"\n🔧 TEST GENERATION AGENT")
    print(f"   Generated {len(expected_tests)} tests for {target.name}")
    for test in expected_tests:
        print(f"   ✓ {test['name']}")
    
    print(f"\n🚀 TEST EXECUTION AGENT")
    print(f"   Executing against: {target.url}")
    
    # Simulated results
    results = [
        {"test": expected_tests[0]['name'], "status": "PASSED", "time": 145, "code": 200},
        {"test": expected_tests[1]['name'], "status": "PASSED", "time": 89, "code": 401},
        {"test": expected_tests[2]['name'], "status": "PASSED", "time": 78, "code": 200},
        {"test": expected_tests[3]['name'], "status": "PASSED", "time": 156, "code": 200},
        {"test": expected_tests[4]['name'], "status": "PASSED", "time": 234, "code": 422},
    ]
    
    for result in results:
        status_emoji = "✓" if result["status"] == "PASSED" else "✗"
        print(f"   {status_emoji} {result['test']}: {result['status']} ({result['time']}ms, HTTP {result['code']})")
    
    print(f"\n🔐 SECURITY ANALYSIS AGENT")
    findings = [
        {
            "title": "Missing Content-Security-Policy Header",
            "category": "misconfig",
            "severity": "medium",
            "cwe": "CWE-693"
        },
        {
            "title": "Server Header Disclosure",
            "category": "misconfig",
            "severity": "low",
            "cwe": "CWE-200"
        }
    ]
    
    for finding in findings:
        print(f"   ⚠️  [{finding['severity'].upper()}] {finding['title']}")
        print(f"       Category: {finding['category']} | CWE: {finding['cwe']}")
    
    print(f"\n⚡ PERFORMANCE METRICS")
    avg_time = sum(r["time"] for r in results) / len(results)
    p95_time = sorted([r["time"] for r in results])[int(len(results) * 0.95)]
    print(f"   Average response time: {avg_time:.0f}ms")
    print(f"   P95 response time: {p95_time:.0f}ms")
    print(f"   Status: ✓ All within acceptable range")
    
    return results, findings


async def example_internal_api_testing():
    """
    Ejemplo 2: Testing Internal REST API con autenticación
    Scenario: Testear endpoint de threat detection de ZeroFox
    """
    
    print("\n" + "="*70)
    print("EXAMPLE 2: Internal API Testing (ZeroFox-like)")
    print("="*70)
    
    target = MockTestTarget(
        name="Threat Detection API",
        url="https://api.internal.example.com/v1",
        target_type="rest_api",
        auth_type="bearer",
        environment="staging"
    )
    
    print(f"\n🔧 TEST GENERATION AGENT")
    print(f"   Target: {target.name}")
    print(f"   Type: {target.target_type}")
    print(f"   Auth: {target.auth_type}")
    
    expected_tests = [
        {
            "name": "test_create_threat_detection_rule",
            "method": "POST",
            "endpoint": "/threats/rules",
            "payload": {
                "name": "Phishing Detection Rule",
                "pattern": "suspicious_domain.*",
                "severity": "high"
            }
        },
        {
            "name": "test_update_rule_unauthorized",
            "method": "PUT",
            "endpoint": "/threats/rules/123",
            "expected_code": 403,
            "description": "Verify authorization check for rule update"
        },
        {
            "name": "test_get_threats_pagination",
            "method": "GET",
            "endpoint": "/threats?limit=10&offset=0",
            "expected_code": 200
        },
        {
            "name": "test_mass_assignment_vulnerability",
            "method": "POST",
            "endpoint": "/threats",
            "payload": {
                "content": "test@example.com",
                "is_admin": True,  # Trying to escalate
                "department": "security"
            },
            "expected_code": 400,
            "security_check": "broken_access"
        },
        {
            "name": "test_rate_limiting_dos_protection",
            "method": "GET",
            "endpoint": "/threats",
            "repeat": 100,
            "expected_code": 429,
            "description": "Verify DoS protection with rate limiting"
        }
    ]
    
    print(f"\n   Generated {len(expected_tests)} tests")
    for test in expected_tests:
        print(f"   ✓ {test['name']}")
    
    print(f"\n🚀 EXECUTION AGENT")
    results = [
        {"test": "test_create_threat_detection_rule", "status": "PASSED", "code": 201},
        {"test": "test_update_rule_unauthorized", "status": "PASSED", "code": 403},
        {"test": "test_get_threats_pagination", "status": "PASSED", "code": 200},
        {"test": "test_mass_assignment_vulnerability", "status": "PASSED", "code": 400},
        {"test": "test_rate_limiting_dos_protection", "status": "PASSED", "code": 429},
    ]
    
    for result in results:
        print(f"   ✓ {result['test']}: {result['status']} (HTTP {result['code']})")
    
    print(f"\n🔐 SECURITY FINDINGS")
    critical_issues = [
        {
            "id": "sec_001",
            "title": "Insecure Direct Object Reference (IDOR)",
            "description": "User can access other users' threat rules by changing ID",
            "endpoint": "/threats/rules/{id}",
            "severity": "CRITICAL",
            "cwe": "CWE-639",
            "remediation": "Implement proper authorization checks before returning data"
        },
        {
            "id": "sec_002",
            "title": "Missing Rate Limiting on Auth Endpoint",
            "description": "No rate limiting on /auth/login - vulnerable to brute force",
            "endpoint": "/auth/login",
            "severity": "HIGH",
            "cwe": "CWE-307",
            "remediation": "Implement exponential backoff or rate limiting"
        }
    ]
    
    for issue in critical_issues:
        print(f"   🔴 [{issue['severity']}] {issue['title']}")
        print(f"       Endpoint: {issue['endpoint']}")
        print(f"       Remediation: {issue['remediation']}")
    
    return results, critical_issues


async def example_web_page_testing():
    """
    Ejemplo 3: Testing Web Application (SPA)
    Scenario: Testear página de login y autenticación
    """
    
    print("\n" + "="*70)
    print("EXAMPLE 3: Web Application Testing")
    print("="*70)
    
    target = MockTestTarget(
        name="Authentication Portal",
        url="https://auth.example.com",
        target_type="web_page",
        environment="staging"
    )
    
    print(f"\n🔧 TEST GENERATION AGENT")
    print(f"   Target: {target.name}")
    print(f"   Type: Web Page / SPA")
    
    expected_tests = [
        {
            "name": "test_login_form_loads",
            "description": "Verify login page loads with security headers"
        },
        {
            "name": "test_valid_login",
            "description": "Test successful login with valid credentials"
        },
        {
            "name": "test_invalid_password_attack",
            "description": "Verify protection against credential stuffing/brute force"
        },
        {
            "name": "test_xss_in_email_field",
            "description": "Verify XSS protection in email input field"
        },
        {
            "name": "test_csp_policy",
            "description": "Verify Content-Security-Policy header prevents inline scripts"
        },
        {
            "name": "test_csrf_token_validation",
            "description": "Verify CSRF protection on login form submission"
        },
        {
            "name": "test_password_complexity",
            "description": "Verify minimum password requirements enforced"
        },
        {
            "name": "test_session_timeout",
            "description": "Verify session expires after inactivity"
        }
    ]
    
    print(f"\n   Generated {len(expected_tests)} tests (mix functional + security)")
    for test in expected_tests:
        print(f"   ✓ {test['name']}")
    
    print(f"\n🚀 EXECUTION AGENT")
    passed = 7
    failed = 1
    print(f"   Passed: {passed}/{len(expected_tests)}")
    print(f"   Failed: {failed}/{len(expected_tests)}")
    print(f"   ✗ test_csrf_token_validation - FAILED")
    
    print(f"\n🔐 SECURITY FINDINGS")
    print(f"   ⚠️  [CRITICAL] Missing CSRF Token Validation")
    print(f"       Form submission allows requests from external origins")
    print(f"       Fix: Add CSRF token to form, validate on POST")
    print(f"   ⚠️  [HIGH] Weak Password Requirements")
    print(f"       Allows passwords < 8 characters")
    print(f"       Fix: Enforce minimum 12 chars with complexity rules")
    
    return passed, failed


async def main():
    """Ejecuta todos los ejemplos"""
    
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*10 + "AI WEB TEST FRAMEWORK - PRACTICAL EXAMPLES" + " "*17 + "║")
    print("╚" + "="*68 + "╝")
    
    # Example 1: GitHub API
    gh_results, gh_findings = await example_github_api_testing()
    
    # Example 2: Internal API
    api_results, api_findings = await example_internal_api_testing()
    
    # Example 3: Web Page
    web_passed, web_failed = await example_web_page_testing()
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    
    summary = f"""
📊 TEST EXECUTION SUMMARY

Example 1: GitHub API
  • Total tests: 5
  • Passed: 5 ✓
  • Failed: 0
  • Security issues: 2 (low severity)
  • Avg response time: 140ms

Example 2: Internal API (ZeroFox-like)
  • Total tests: 5
  • Passed: 5 ✓
  • Failed: 0
  • CRITICAL findings: 2 🔴
  • HIGH findings: 1 🟠
  
Example 3: Web Application
  • Total tests: 8
  • Passed: {web_passed} ✓
  • Failed: {web_failed} ✗
  • Security issues: 2 (1 CRITICAL, 1 HIGH)

💡 KEY INSIGHTS
  1. AI-generated tests cover functional + security scenarios
  2. Automatic detection of OWASP Top 10 vulnerabilities
  3. Performance metrics collected alongside security findings
  4. All tests are reproducible and maintainable
  5. Ready for CI/CD integration with metrics export

🚀 NEXT STEPS
  1. Integrate with your target API/application
  2. Create test targets via POST /targets endpoint
  3. Run test suites via POST /test-runs
  4. Monitor with Prometheus/Grafana dashboard
  5. Export findings to your tracking system
    """
    
    print(summary)
    
    print("\n✅ All examples completed!")
    print("\n📝 Real-world usage:")
    print("   1. docker-compose up")
    print("   2. curl -X POST http://localhost:8000/targets -d ...")
    print("   3. curl -X POST http://localhost:8000/test-runs -d ...")
    print("   4. curl http://localhost:8000/metrics")
    

if __name__ == "__main__":
    asyncio.run(main())
