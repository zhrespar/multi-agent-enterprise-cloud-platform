"""FastAPI entry point for the local MVP (simulation; no AWS, no real LLM).

Run:  uvicorn app.main:app --reload   →  http://localhost:8000
Demo authentication: the UI sends X-Role / X-User headers. This is NOT real authentication;
in the target design identity comes from a Cognito-issued JWT validated at API Gateway.
"""
from __future__ import annotations

import json
import os

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .data import connect, seed
from .engine import APPROVAL_RULES, QUEUE, ROLES, SCENARIOS, Platform, now

DATA_DIR = os.environ.get("MVP_DATA_DIR", os.path.join(os.path.dirname(__file__), "..", "data"))
os.makedirs(DATA_DIR, exist_ok=True)


def build_platform(db_path: str | None = None) -> Platform:
    con = connect(db_path or os.path.join(DATA_DIR, "enterprise.db"))
    seed(con)
    return Platform(con, DATA_DIR)


app = FastAPI(title="Group 26 — Multi-Agent Enterprise Platform (local MVP)", version="1.0.0")
app.state.p = build_platform(os.environ.get("MVP_DB"))
STATIC = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=STATIC), name="static")


class Identity(BaseModel):
    user: str
    role: str


def identity(x_role: str = Header("employee"), x_user: str = Header("demo.user")) -> Identity:
    if x_role not in ROLES:
        raise HTTPException(401, "unknown role")
    return Identity(user=x_user, role=x_role)


def require(*roles):
    def dep(i: Identity = Depends(identity)) -> Identity:
        if i.role not in roles and i.role != "admin":
            raise HTTPException(403, f"role '{i.role}' not permitted")
        return i
    return dep


def P() -> Platform:
    return app.state.p


def rows(sql, args=()):
    return [dict(r) for r in P().con.execute(sql, args)]


@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC, "index.html"))


@app.get("/api/health")
def health():
    return {"status": "ok", "mode": "local-simulation", "aws": False, "llm": "deterministic-mock", "time": now()}


@app.get("/api/dashboard")
def dashboard(i: Identity = Depends(identity)):
    p = P()
    st = {r["status"]: r["n"] for r in rows("SELECT status, COUNT(*) n FROM workflow_run GROUP BY status")}
    return {
        "departments": rows("SELECT category, COUNT(*) n FROM department GROUP BY category"),
        "revenue_paid": p.con.execute("SELECT COALESCE(SUM(amount),0) FROM invoice WHERE status='paid'").fetchone()[0],
        "orders": p.con.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
        "active_projects": p.con.execute("SELECT COUNT(*) FROM project WHERE status IN ('active','planning')").fetchone()[0],
        "pending_approvals": p.con.execute("SELECT COUNT(*) FROM approval_request WHERE status='pending'").fetchone()[0],
        "workflows": st, "agents": len(rows("SELECT name FROM agent")),
        "notifications": rows("SELECT * FROM notification WHERE recipient_role IN (?, 'all') ORDER BY id DESC LIMIT 8", (i.role,)),
    }


@app.get("/api/departments")
def departments(i: Identity = Depends(identity)):
    return rows("SELECT * FROM department ORDER BY category, code")


@app.get("/api/agents")
def agents(i: Identity = Depends(identity)):
    out = rows("SELECT * FROM agent")
    usage = P().model.usage_by_role
    for a in out:
        a["tools"] = json.loads(a["tools"])
        a["calls"] = usage.get(a["name"], {}).get("calls", 0)
        a["tokens"] = usage.get(a["name"], {}).get("tokens", 0)
    return out


@app.get("/api/scenarios")
def scenarios():
    return SCENARIOS


class StartReq(BaseModel):
    scenario: str
    payload: dict = {}
    idempotency_key: str | None = None


@app.post("/api/workflows", status_code=202)
def start_workflow(req: StartReq, i: Identity = Depends(identity)):
    try:
        return P().start(req.scenario, req.payload, i.user, i.role, req.idempotency_key)
    except PermissionError as e:
        raise HTTPException(403, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/api/workflows")
def list_workflows(i: Identity = Depends(identity)):
    return rows("SELECT id, scenario, title, status, started_by, created, updated FROM workflow_run ORDER BY created DESC")


@app.get("/api/workflows/{wid}")
def get_workflow(wid: str, i: Identity = Depends(identity)):
    try:
        return P().get(wid)
    except KeyError:
        raise HTTPException(404, "not found")


@app.get("/api/approvals")
def approvals(i: Identity = Depends(identity)):
    return rows("SELECT * FROM approval_request ORDER BY id DESC")


class Decision(BaseModel):
    approve: bool
    comment: str = ""


@app.post("/api/approvals/{aid}")
def decide(aid: int, d: Decision, i: Identity = Depends(identity)):
    try:
        return P().decide(aid, d.approve, i.user, i.role, d.comment)
    except PermissionError as e:
        raise HTTPException(403, str(e))
    except KeyError as e:
        raise HTTPException(409, str(e))


@app.get("/api/products")
def products(i: Identity = Depends(identity)):
    return rows("SELECT p.*, i.on_hand, i.reserved FROM product p LEFT JOIN inventory i ON i.product_id=p.id ORDER BY p.id")


@app.get("/api/customers")
def customers(i: Identity = Depends(require("sales_manager", "employee", "executive"))):
    return rows("SELECT * FROM customer ORDER BY id")


@app.get("/api/orders")
def orders(i: Identity = Depends(identity)):
    return rows("SELECT o.*, p.sku FROM orders o JOIN product p ON p.id=o.product_id ORDER BY o.id DESC LIMIT 50")


@app.get("/api/projects")
def projects(i: Identity = Depends(identity)):
    return rows("SELECT pr.*, c.name AS customer FROM project pr LEFT JOIN customer c ON c.id=pr.customer_id ORDER BY pr.id DESC")


@app.get("/api/finance")
def finance(i: Identity = Depends(require("finance_manager", "executive"))):
    return {"invoices": rows("SELECT * FROM invoice ORDER BY id DESC LIMIT 40"),
            "by_status": rows("SELECT status, COUNT(*) n, SUM(amount) total FROM invoice GROUP BY status"),
            "budgets": rows("SELECT code, name, budget FROM department ORDER BY budget DESC")}


@app.get("/api/hr")
def hr(i: Identity = Depends(identity)):
    full = i.role in ("hr_manager", "admin")
    cols = "id, name, dept, role, skills, utilization" + (", salary" if full else "")
    return {"salary_visible": full, "employees": rows(f"SELECT {cols} FROM employee ORDER BY dept, id")}


@app.get("/api/audit")
def audit(i: Identity = Depends(require("executive", "finance_manager"))):
    return {"chain_valid": P().verify_audit_chain(), "entries": rows("SELECT * FROM audit_log ORDER BY id DESC LIMIT 100")}


@app.get("/api/monitoring")
def monitoring(i: Identity = Depends(identity)):
    p = P()
    m = p.model
    cost = m.input_tokens / 1e6 * 1.0 + m.output_tokens / 1e6 * 5.0  # illustrative small-model token prices (assumption)
    return {"queue_depth": p.queue.depth(QUEUE), "dlq_depth": p.queue.depth(QUEUE + "-dlq"), "model_calls": m.calls,
            "input_tokens": m.input_tokens, "output_tokens": m.output_tokens, "estimated_token_cost_usd": round(cost, 4),
            "agent_executions": rows("SELECT status, COUNT(*) n, SUM(attempts) attempts FROM agent_execution GROUP BY status"),
            "events": p.bus.history[-20:], "approval_rules": APPROVAL_RULES}


@app.get("/api/architecture")
def architecture():
    return {"ports": {"StorageProvider": ["LocalStorage", "Amazon S3"], "QueueProvider": ["InMemoryQueue", "Amazon SQS"],
                      "EventBus": ["LocalEventBus", "Amazon EventBridge"], "ModelProvider": ["MockModelProvider", "Amazon Bedrock"],
                      "WorkflowEngine": ["Platform state machine", "AWS Step Functions"], "Database": ["SQLite", "Amazon RDS for PostgreSQL"]},
            "note": "Left = implemented local adapter, right = AWS target (design only, not deployed)."}
