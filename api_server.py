"""
FastAPI wrapper para AI Web Test Framework
Expone como servicio HTTP con CI/CD integration
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import asyncio
import json
import os
from datetime import datetime, timedelta
import sqlite3
from pathlib import Path

# Import nuestro framework
# from ai_web_test_framework import (
#     AIWebTestFramework, TestTarget, TestTarget as TargetType
# )

app = FastAPI(
    title="AI Web Test Framework API",
    description="Multi-agent system for API/Web testing with security & DevOps integration",
    version="1.0.0"
)

# ============================================================================
# PYDANTIC MODELS (API request/response)
# ============================================================================

class TestTargetRequest(BaseModel):
    """Request model para crear un test target"""
    name: str = Field(..., description="Nombre del target")
    url: str = Field(..., description="URL del API/webapp")
    target_type: str = Field(..., description="rest_api|graphql_api|web_page|web_app|webhook")
    auth_type: Optional[str] = Field(None, description="bearer|api_key|oauth2|basic")
    auth_token: Optional[str] = Field(None, description="Token/API key")
    environment: str = Field("staging", description="staging|prod|dev")
    request_timeout: int = Field(30, description="Request timeout en segundos")

class TestRunRequest(BaseModel):
    """Request para ejecutar tests"""
    target_name: str = Field(..., description="Nombre del target a testear")
    test_types: List[str] = Field(["functional", "security"], description="Tipos de tests a generar")
    include_performance: bool = Field(True, description="Incluir análisis de performance")

class TestRunResponse(BaseModel):
    """Response de ejecución de tests"""
    run_id: str
    target_name: str
    status: str  # pending, running, completed, failed
    total_tests: int
    passed: int
    failed: int
    security_issues: int
    created_at: str
    completed_at: Optional[str] = None

class SecurityFindingResponse(BaseModel):
    """Reporte de security finding"""
    id: str
    title: str
    category: str
    severity: str
    description: str
    remediation: str
    cwe_id: Optional[str] = None

# ============================================================================
# DATABASE (SQLite para simplificar)
# ============================================================================

DB_PATH = "/data/test_framework.db"  # Volumen Docker

def init_db():
    """Inicializa base de datos"""
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Tabla de targets
    c.execute("""
        CREATE TABLE IF NOT EXISTS targets (
            id TEXT PRIMARY KEY,
            name TEXT UNIQUE,
            url TEXT,
            target_type TEXT,
            auth_type TEXT,
            environment TEXT,
            created_at TEXT
        )
    """)
    
    # Tabla de test runs
    c.execute("""
        CREATE TABLE IF NOT EXISTS test_runs (
            id TEXT PRIMARY KEY,
            target_name TEXT,
            status TEXT,
            total_tests INT,
            passed INT,
            failed INT,
            security_issues INT,
            created_at TEXT,
            completed_at TEXT,
            report_json TEXT,
            FOREIGN KEY(target_name) REFERENCES targets(name)
        )
    """)
    
    # Tabla de findings
    c.execute("""
        CREATE TABLE IF NOT EXISTS security_findings (
            id TEXT PRIMARY KEY,
            run_id TEXT,
            title TEXT,
            category TEXT,
            severity TEXT,
            description TEXT,
            remediation TEXT,
            cwe_id TEXT,
            found_at TEXT,
            FOREIGN KEY(run_id) REFERENCES test_runs(id)
        )
    """)
    
    conn.commit()
    conn.close()

# ============================================================================
# ROUTES
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Inicializa BD al arrancar"""
    init_db()
    print("✓ Database initialized")

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check para K8s/Docker"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.get("/metrics", tags=["Monitoring"])
async def get_metrics():
    """Métricas en formato Prometheus"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute("SELECT COUNT(*) FROM test_runs WHERE status='completed'")
    completed_runs = c.fetchone()[0]
    
    c.execute("SELECT SUM(security_issues) FROM test_runs WHERE status='completed'")
    total_security_issues = c.fetchone()[0] or 0
    
    c.execute("SELECT AVG(passed) FROM test_runs WHERE status='completed'")
    avg_pass_rate = (c.fetchone()[0] or 0) * 100
    
    conn.close()
    
    prometheus_format = f"""# HELP ai_test_framework_completed_runs Total completed test runs
# TYPE ai_test_framework_completed_runs counter
ai_test_framework_completed_runs {completed_runs}

# HELP ai_test_framework_security_issues Total security issues found
# TYPE ai_test_framework_security_issues counter
ai_test_framework_security_issues {total_security_issues}

# HELP ai_test_framework_avg_pass_rate Average pass rate
# TYPE ai_test_framework_avg_pass_rate gauge
ai_test_framework_avg_pass_rate {avg_pass_rate:.2f}
"""
    
    return prometheus_format

# ---- TARGETS ----

@app.post("/targets", tags=["Targets"], response_model=Dict[str, str])
async def create_target(target_req: TestTargetRequest):
    """Crea un nuevo test target (API endpoint o página)"""
    
    import hashlib
    target_id = hashlib.md5(target_req.name.encode()).hexdigest()[:8]
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    try:
        c.execute("""
            INSERT INTO targets (id, name, url, target_type, auth_type, environment, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            target_id,
            target_req.name,
            target_req.url,
            target_req.target_type,
            target_req.auth_type,
            target_req.environment,
            datetime.now().isoformat()
        ))
        conn.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail=f"Target '{target_req.name}' already exists")
    finally:
        conn.close()
    
    return {
        "id": target_id,
        "name": target_req.name,
        "message": "Target created successfully"
    }

@app.get("/targets", tags=["Targets"])
async def list_targets():
    """Lista todos los test targets"""
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute("SELECT id, name, url, target_type, environment, created_at FROM targets")
    targets = c.fetchall()
    conn.close()
    
    return {
        "targets": [
            {
                "id": t[0],
                "name": t[1],
                "url": t[2],
                "target_type": t[3],
                "environment": t[4],
                "created_at": t[5]
            }
            for t in targets
        ]
    }

# ---- TEST EXECUTION ----

@app.post("/test-runs", tags=["Testing"], response_model=TestRunResponse)
async def start_test_run(test_req: TestRunRequest, background_tasks: BackgroundTasks):
    """Inicia una suite de tests (async)"""
    
    import hashlib
    run_id = f"run_{hashlib.md5(f'{test_req.target_name}_{datetime.now().isoformat()}'.encode()).hexdigest()[:8]}"
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Valida que el target exista
    c.execute("SELECT * FROM targets WHERE name=?", (test_req.target_name,))
    if not c.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail=f"Target '{test_req.target_name}' not found")
    
    # Crea el test run
    c.execute("""
        INSERT INTO test_runs (id, target_name, status, total_tests, passed, failed, security_issues, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (run_id, test_req.target_name, "pending", 0, 0, 0, 0, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    
    # Ejecuta en background (con FastAPI BackgroundTasks)
    background_tasks.add_task(_execute_test_run, run_id, test_req)
    
    return TestRunResponse(
        run_id=run_id,
        target_name=test_req.target_name,
        status="pending",
        total_tests=0,
        passed=0,
        failed=0,
        security_issues=0,
        created_at=datetime.now().isoformat()
    )

async def _execute_test_run(run_id: str, test_req: TestRunRequest):
    """Background task para ejecutar tests"""
    
    # Aquí va la lógica de ejecución real
    # Por ahora, simulamos
    
    await asyncio.sleep(2)  # Simula ejecución
    
    # Actualiza BD
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute("""
        UPDATE test_runs 
        SET status='completed', total_tests=5, passed=4, failed=1, security_issues=2, completed_at=?
        WHERE id=?
    """, (datetime.now().isoformat(), run_id))
    
    conn.commit()
    conn.close()

@app.get("/test-runs/{run_id}", tags=["Testing"], response_model=TestRunResponse)
async def get_test_run(run_id: str):
    """Obtiene el estado de un test run"""
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute("""
        SELECT id, target_name, status, total_tests, passed, failed, security_issues, created_at, completed_at
        FROM test_runs WHERE id=?
    """, (run_id,))
    
    row = c.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="Test run not found")
    
    return TestRunResponse(
        run_id=row[0],
        target_name=row[1],
        status=row[2],
        total_tests=row[3],
        passed=row[4],
        failed=row[5],
        security_issues=row[6],
        created_at=row[7],
        completed_at=row[8]
    )

@app.get("/test-runs/{run_id}/findings", tags=["Testing"])
async def get_findings(run_id: str):
    """Obtiene security findings de un test run"""
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute("""
        SELECT id, title, category, severity, description, remediation, cwe_id
        FROM security_findings WHERE run_id=?
        ORDER BY severity DESC
    """, (run_id,))
    
    findings = c.fetchall()
    conn.close()
    
    return {
        "run_id": run_id,
        "findings": [
            {
                "id": f[0],
                "title": f[1],
                "category": f[2],
                "severity": f[3],
                "description": f[4],
                "remediation": f[5],
                "cwe_id": f[6]
            }
            for f in findings
        ]
    }

@app.get("/test-runs/{run_id}/report", tags=["Testing"])
async def get_full_report(run_id: str):
    """Obtiene el reporte completo (JSON)"""
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute("""
        SELECT id, target_name, status, total_tests, passed, failed, security_issues, created_at, completed_at, report_json
        FROM test_runs WHERE id=?
    """, (run_id,))
    
    row = c.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="Test run not found")
    
    report_json = json.loads(row[9]) if row[9] else {}
    
    return {
        "run_id": row[0],
        "target_name": row[1],
        "status": row[2],
        "summary": {
            "total": row[3],
            "passed": row[4],
            "failed": row[5],
            "security_issues": row[6]
        },
        "timestamps": {
            "created": row[7],
            "completed": row[8]
        },
        "report": report_json
    }

# ---- WEBHOOKS / NOTIFICATIONS ----

@app.post("/webhooks/slack", tags=["Webhooks"])
async def post_to_slack(run_id: str):
    """
    Envía notificación a Slack cuando termina un test run
    Usa Slack Webhook URL desde env vars
    """
    
    slack_webhook = os.getenv("SLACK_WEBHOOK_URL")
    if not slack_webhook:
        raise HTTPException(status_code=400, detail="SLACK_WEBHOOK_URL not configured")
    
    # Obtiene datos del run
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT target_name, status, passed, failed, security_issues FROM test_runs WHERE id=?", (run_id,))
    run_data = c.fetchone()
    conn.close()
    
    if not run_data:
        raise HTTPException(status_code=404, detail="Test run not found")
    
    # Formatea mensaje para Slack
    emoji = "✅" if run_data[2] > run_data[3] else "⚠️"
    
    slack_message = {
        "text": f"{emoji} Test Run Completed: {run_data[0]}",
        "blocks": [
            {
                "type": "header",
                "text": {"type": "plain_text", "text": "🧪 Test Run Report"}
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Target:*\n{run_data[0]}"},
                    {"type": "mrkdwn", "text": f"*Status:*\n{run_data[1]}"},
                    {"type": "mrkdwn", "text": f"*Passed:*\n{run_data[2]}"},
                    {"type": "mrkdwn", "text": f"*Failed:*\n{run_data[3]}"},
                ]
            },
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"🔐 Security Issues: {run_data[4]}"}
            }
        ]
    }
    
    # Aquí iría la llamada real a Slack webhook
    # import requests
    # requests.post(slack_webhook, json=slack_message)
    
    return {"message": "Slack notification queued"}

# ---- DOCUMENTATION ----

@app.get("/docs/swagger", tags=["Documentation"])
async def swagger_docs():
    """OpenAPI/Swagger documentation"""
    return app.openapi()

# ============================================================================
# RUN
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    # Lee config desde env vars
    host = os.getenv("APP_HOST", "0.0.0.0")
    port = int(os.getenv("APP_PORT", "8000"))
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info"
    )
