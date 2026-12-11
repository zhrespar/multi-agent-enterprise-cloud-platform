"""Multi-agent engine: orchestrator, supervisor, specialist agents (deterministic mocks),
policy validation, durable-workflow simulation with human approval, retries, DLQ, idempotency.

All "AI" output in this MVP is SIMULATED by deterministic rules + MockModelProvider.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone

from .adapters import InMemoryQueue, LocalEventBus, LocalStorage, MockModelProvider, detect_injection, redact_pii

ROLES = ["admin", "executive", "sales_manager", "finance_manager", "hr_manager", "employee", "customer"]

SCENARIOS = {
    "A": {"title": "New B2B customer → approved quote", "start_roles": ["sales_manager", "employee", "admin"]},
    "B": {"title": "Product development → launch-ready", "start_roles": ["employee", "executive", "admin"]},
    "C": {"title": "E-commerce order → fulfilment & ledger", "start_roles": ["customer", "employee", "admin", "sales_manager"]},
    "D": {"title": "Digital transformation engagement", "start_roles": ["sales_manager", "employee", "admin"]},
    "E": {"title": "Executive decision-support report", "start_roles": ["executive", "admin"]},
}

APPROVAL_RULES = {  # action -> (required approver role, threshold, risk)
    "issue_quote": ("sales_manager", 50000, "high"),
    "launch_product": ("executive", 0, "high"),
    "approve_large_order": ("finance_manager", 10000, "high"),
    "sign_engagement": ("sales_manager", 0, "high"),
    "publish_board_report": ("executive", 0, "medium"),
}

QUEUE = "agent-tasks"


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class PolicyViolation(Exception):
    pass


class Platform:
    def __init__(self, con, data_dir: str):
        self.con = con
        self.storage = LocalStorage(f"{data_dir}/objects")
        self.queue = InMemoryQueue(max_receive=3)
        self.bus = LocalEventBus()
        self.model = MockModelProvider()
        self.bus.subscribe("workflow.requested", self._on_requested)

    # ------------------------------------------------------------------ audit (hash chain)
    def audit(self, actor: str, action: str, resource: str, detail: dict | str = "") -> None:
        prev = self.con.execute("SELECT hash FROM audit_log ORDER BY id DESC LIMIT 1").fetchone()
        prev_hash = prev["hash"] if prev else "GENESIS"
        d = json.dumps(detail, default=str) if not isinstance(detail, str) else detail
        ts = now()
        h = hashlib.sha256(f"{prev_hash}|{ts}|{actor}|{action}|{resource}|{d}".encode()).hexdigest()
        self.con.execute("INSERT INTO audit_log(ts,actor,action,resource,detail,prev_hash,hash) VALUES (?,?,?,?,?,?,?)",
                         (ts, actor, action, resource, d, prev_hash, h))
        self.con.commit()

    def verify_audit_chain(self) -> bool:
        prev = "GENESIS"
        for r in self.con.execute("SELECT * FROM audit_log ORDER BY id"):
            h = hashlib.sha256(f"{prev}|{r['ts']}|{r['actor']}|{r['action']}|{r['resource']}|{r['detail']}".encode()).hexdigest()
            if r["prev_hash"] != prev or r["hash"] != h:
                return False
            prev = r["hash"]
        return True

    def notify(self, role: str, msg: str) -> None:
        self.con.execute("INSERT INTO notification(recipient_role,message,created) VALUES (?,?,?)", (role, msg, now()))
        self.con.commit()

    # ------------------------------------------------------------------ workflow API
    def start(self, scenario: str, payload: dict, actor: str, role: str, idem: str | None = None) -> dict:
        if scenario not in SCENARIOS:
            raise ValueError("unknown scenario")
        if role not in SCENARIOS[scenario]["start_roles"]:
            raise PermissionError(f"role '{role}' may not start scenario {scenario}")
        idem = idem or str(uuid.uuid4())
        existing = self.con.execute("SELECT id FROM workflow_run WHERE idempotency_key=?", (idem,)).fetchone()
        if existing:  # idempotent replay: same request → same workflow, no duplicate side effects
            return self.get(existing["id"]) | {"idempotent_replay": True}
        wid = "wf-" + uuid.uuid4().hex[:10]
        # transactional write of request + "outbox" event (single SQLite transaction)
        self.con.execute("INSERT INTO workflow_run VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                         (wid, scenario, SCENARIOS[scenario]["title"], "queued", actor, json.dumps(payload), "{}", "[]", now(), now(), idem))
        self.con.commit()
        self.audit(actor, "workflow.start", wid, {"scenario": scenario, "role": role})
        self.bus.publish("workflow.requested", {"workflow_id": wid})
        return self.get(wid)

    def _on_requested(self, detail: dict) -> None:
        self.queue.send(QUEUE, {"workflow_id": detail["workflow_id"]})
        self.drain()

    def drain(self) -> None:
        """Agent-worker loop (synchronous in the MVP, ECS workers polling SQS in the target design)."""
        while (msg := self.queue.receive(QUEUE)) is not None:
            try:
                self._execute(msg["workflow_id"])
            except Exception as e:  # unexpected failure → retry, then DLQ
                outcome = self.queue.nack(QUEUE, msg)
                self._update(msg["workflow_id"], status="failed" if outcome == "dlq" else "retrying",
                             output={"error": str(e), "queue_outcome": outcome})
                self.audit("agent-worker", f"workflow.{outcome}", msg["workflow_id"], str(e))
                if outcome == "dlq":
                    self.notify("admin", f"Workflow {msg['workflow_id']} moved to DLQ: {e}")

    def get(self, wid: str) -> dict:
        r = self.con.execute("SELECT * FROM workflow_run WHERE id=?", (wid,)).fetchone()
        if not r:
            raise KeyError(wid)
        d = dict(r)
        d["input"], d["output"], d["steps"] = json.loads(d["input"]), json.loads(d["output"]), json.loads(d["steps"])
        d["approvals"] = [dict(a) for a in self.con.execute("SELECT * FROM approval_request WHERE workflow_id=?", (wid,))]
        return d

    def _update(self, wid: str, status=None, output=None, steps=None) -> None:
        cur = self.get(wid)
        self.con.execute("UPDATE workflow_run SET status=?, output=?, steps=?, updated=? WHERE id=?",
                         (status or cur["status"], json.dumps(output if output is not None else cur["output"], default=str),
                          json.dumps(steps if steps is not None else cur["steps"], default=str), now(), wid))
        self.con.commit()

    # ------------------------------------------------------------------ agent invocation
    def run_agent(self, wid: str, agent: str, task: str, context: dict, steps: list, group: str = "seq") -> dict:
        """Calls one specialist agent with timeout/retry semantics and records an agent_execution."""
        attempts, last_err = 0, None
        while attempts < 3:
            attempts += 1
            try:
                meta = self.model.complete(agent, task, context)
                out = AGENT_LOGIC[agent](self, task, context, meta)
                out = json.loads(redact_pii(json.dumps(out, default=str)))  # data-leakage prevention on outputs
                self.con.execute("INSERT INTO agent_execution(workflow_id,agent,status,attempts,tokens,output,created) VALUES (?,?,?,?,?,?,?)",
                                 (wid, agent, "succeeded", attempts, meta["tokens"], json.dumps(out, default=str), now()))
                self.con.commit()
                steps.append({"agent": agent, "task": task, "status": "succeeded", "attempts": attempts, "mode": group,
                              "confidence": meta["confidence"], "output": out})
                return out
            except TimeoutError as e:  # transient: retry (exponential back-off is simulated, not slept)
                last_err = e
        self.con.execute("INSERT INTO agent_execution(workflow_id,agent,status,attempts,tokens,output,created) VALUES (?,?,?,?,?,?,?)",
                         (wid, agent, "failed", attempts, 0, json.dumps({"error": str(last_err)}), now()))
        self.con.commit()
        steps.append({"agent": agent, "task": task, "status": "failed", "attempts": attempts, "mode": group})
        raise RuntimeError(f"{agent} failed after {attempts} attempts: {last_err}")

    # ------------------------------------------------------------------ orchestration
    def _execute(self, wid: str) -> None:
        wf = self.get(wid)
        if wf["status"] not in ("queued", "retrying"):
            return
        payload, steps, ctx = wf["input"], [], {}
        self._update(wid, status="running")
        plan = self.run_agent(wid, "Central Orchestrator Agent", "plan", {"scenario": wf["scenario"], "payload": payload}, steps)
        # Security & Policy Validation on untrusted input BEFORE any specialist sees it
        sec = self.run_agent(wid, "Security and Policy Validation Agent", "screen_input", {"payload": payload}, steps)
        if sec["blocked"]:
            self._update(wid, status="blocked", output={"reason": "prompt-injection / policy violation detected", "patterns": sec["patterns"]}, steps=steps)
            self.audit("Security and Policy Validation Agent", "workflow.blocked", wid, sec)
            self.notify("admin", f"Workflow {wid} blocked by policy agent")
            return
        for stage in plan["stages"]:
            mode = "parallel" if len(stage) > 1 else "seq"
            for agent, task in stage:  # parallel stages are independent; executed in-process here
                ctx[agent] = self.run_agent(wid, agent, task, {"payload": payload, "ctx": ctx}, steps, mode)
        review = self.run_agent(wid, "Supervisor Agent", "review", {"ctx": ctx, "plan": plan}, steps)
        proposal = PROPOSALS[wf["scenario"]](self, payload, ctx)
        decision = self.run_agent(wid, "Security and Policy Validation Agent", "evaluate_action", {"proposal": proposal}, steps)
        output = {"proposal": proposal, "policy": decision, "review": review}
        if decision["decision"] == "deny":
            self._update(wid, status="rejected_by_policy", output=output, steps=steps)
            return
        if decision["decision"] == "require_approval":
            self.con.execute("INSERT INTO approval_request(workflow_id,action,risk,required_role,summary,status,created) VALUES (?,?,?,?,?,?,?)",
                             (wid, proposal["action"], decision["risk"], decision["required_role"], proposal["summary"], "pending", now()))
            self.con.commit()
            self._update(wid, status="awaiting_approval", output=output, steps=steps)
            self.notify(decision["required_role"], f"Approval needed: {proposal['summary']}")
            self.audit("Security and Policy Validation Agent", "approval.requested", wid, decision)
            return
        result = EXECUTORS[proposal["action"]](self, wid, proposal)
        output["result"] = result
        self._update(wid, status="completed", output=output, steps=steps)
        self.audit("domain-service", f"action.{proposal['action']}", wid, result)

    def decide(self, approval_id: int, approve: bool, actor: str, role: str, comment: str = "") -> dict:
        a = self.con.execute("SELECT * FROM approval_request WHERE id=?", (approval_id,)).fetchone()
        if not a or a["status"] != "pending":
            raise KeyError("approval not pending")
        wf = self.get(a["workflow_id"])
        if role != a["required_role"]:
            raise PermissionError(f"approval requires role '{a['required_role']}'")
        if actor == wf["started_by"]:
            raise PermissionError("separation of duties: requester cannot approve own request")
        status = "approved" if approve else "rejected"
        self.con.execute("UPDATE approval_request SET status=?, decided_by=?, decided=? WHERE id=?", (status, actor, now(), approval_id))
        self.con.commit()
        self.audit(actor, f"approval.{status}", wf["id"], {"approval_id": approval_id, "comment": comment})
        out = wf["output"]
        if approve:  # only now does a real (simulated) side effect happen, via a deterministic domain service
            out["result"] = EXECUTORS[a["action"]](self, wf["id"], out["proposal"])
            self._update(wf["id"], status="completed", output=out)
            self.audit("domain-service", f"action.{a['action']}", wf["id"], out["result"])
        else:
            self._update(wf["id"], status="rejected", output=out)
        return self.get(wf["id"])


# ====================================================================== deterministic agent logic
def _q(p, sql, args=()):
    return [dict(r) for r in p.con.execute(sql, args)]


def a_orchestrator(p, task, c, m):
    plans = {
        "A": [[("CRM Agent", "lookup_customer")], [("Digital Transformation Agent", "needs_analysis")],
              [("Resource Planning Agent", "team_plan"), ("Project Management Agent", "project_plan")],
              [("Finance Agent", "cost_and_price")], [("Legal & Compliance Agent", "contract_checklist")], [("Sales & Upselling Agent", "quote_and_upsell")]],
        "B": [[("Research & Development Agent", "feasibility")], [("Software Engineering Agent", "effort_estimate")],
              [("Finance Agent", "unit_economics"), ("Branding Agent", "brand_check")], [("Marketing Agent", "campaign_plan")], [("Product Management Agent", "launch_plan")]],
        "C": [[("E-Commerce Agent", "stock_check")], [("Finance Agent", "payment_status")], [("Procurement Agent", "reorder_check"), ("Customer Support Agent", "customer_update")]],
        "D": [[("Digital Transformation Agent", "process_analysis")], [("Software Engineering Agent", "solution_design"), ("Research & Development Agent", "tech_scan")],
              [("Project Management Agent", "delivery_plan")], [("Finance Agent", "engagement_estimate")], [("Legal & Compliance Agent", "sow_review")]],
        "E": [[("Data Analytics Agent", "collect_kpis")], [("IT Operations Agent", "platform_health"), ("HR Agent", "workforce_summary")],
              [("Reporting Agent", "draft_report")]],
    }
    s = c["scenario"]
    return {"scenario": s, "stages": plans[s], "budget_tokens": 20000}


def a_security(p, task, c, m):
    if task == "screen_input":
        hits = detect_injection(json.dumps(c["payload"]))
        return {"blocked": bool(hits), "patterns": hits}
    prop = c["proposal"]
    rule = APPROVAL_RULES.get(prop["action"])
    if prop.get("invalid"):
        return {"decision": "deny", "risk": "high", "reason": prop["invalid"]}
    if rule is None:
        return {"decision": "allow", "risk": "low", "required_role": None}
    role, threshold, risk = rule
    if prop.get("amount", 0) >= threshold:
        return {"decision": "require_approval", "risk": risk, "required_role": role,
                "reason": f"{prop['action']} amount {prop.get('amount', 0):,.0f} ≥ threshold {threshold:,}"}
    return {"decision": "allow", "risk": "low", "required_role": None, "reason": "below threshold"}


def a_supervisor(p, task, c, m):
    agents_done = list(c["ctx"].keys())
    return {"checked_outputs": len(agents_done), "schema_valid": True, "quality_score": m["confidence"], "escalate": m["confidence"] < 0.72}


def a_crm(p, task, c, m):
    name = c["payload"].get("customer_name", "")
    rows = _q(p, "SELECT id,name,industry,lifetime_value FROM customer WHERE name=?", (name,))
    return {"existing": bool(rows), "customer": rows[0] if rows else {"name": name, "industry": c["payload"].get("industry", "Unknown")}}


def a_dtx(p, task, c, m):
    pl = c["payload"]
    if task == "needs_analysis":
        need = pl.get("need", "").lower()
        mods = [k for k, kw in {"Web/mobile app": ["app", "portal", "web"], "Data platform": ["data", "report", "analytics"],
                                "AI automation": ["ai", "automation", "agent"], "Cloud migration": ["cloud", "migration", "aws"],
                                "Integration": ["erp", "crm", "integration"]}.items() if any(w in need for w in kw)] or ["Discovery workshop"]
        return {"modules": mods, "skills_needed": sorted({"python", "aws"} | ({"ml"} if "AI automation" in mods else set()) | ({"data"} if "Data platform" in mods else set()))}
    procs = pl.get("processes", [])
    analysed = []
    for i, pr in enumerate(procs):
        score = 40 + (len(pr) * 7 + m["seed"] + i * 13) % 55
        analysed.append({"process": pr, "automation_potential_pct": score, "recommendation": "automate with agents + RPA" if score > 60 else "streamline first"})
    return {"processes": analysed, "top_opportunity": max(analysed, key=lambda x: x["automation_potential_pct"])["process"] if analysed else None}


def a_resource(p, task, c, m):
    need = c["ctx"].get("Digital Transformation Agent", {}).get("skills_needed", ["python"])
    size = int(c["payload"].get("team_size", 4))
    emps = _q(p, "SELECT id,name,dept,role,skills,utilization,salary FROM employee WHERE utilization < 0.8 ORDER BY utilization")
    ranked = sorted(emps, key=lambda e: (-len(set(e["skills"].split(",")) & set(need)), e["utilization"]))[:size]
    return {"team": [{"id": e["id"], "name": e["name"], "role": e["role"], "skills": e["skills"], "monthly_cost": round(e["salary"] / 12)} for e in ranked]}


def a_pm(p, task, c, m):
    months = int(c["payload"].get("duration_months", 4))
    phases = ["Discovery", "Design", "Build", "Test", "Deploy"]
    plan = [{"phase": ph, "weeks": max(1, round(months * 4.3 * w))} for ph, w in zip(phases, [0.1, 0.15, 0.45, 0.2, 0.1])]
    return {"phases": plan, "total_weeks": sum(x["weeks"] for x in plan), "milestones": len(plan)}


def a_finance(p, task, c, m):
    pl, ctx = c["payload"], c["ctx"]
    if task == "cost_and_price":
        team = ctx.get("Resource Planning Agent", {}).get("team", [])
        months = int(pl.get("duration_months", 4))
        labour = sum(t["monthly_cost"] for t in team) * months * 1.25  # overhead factor
        price = round(labour * 1.35, -2)  # deterministic pricing rule (not LLM-generated)
        return {"labour_cost": round(labour), "margin_pct": 35, "price": price, "currency": "USD"}
    if task == "unit_economics":
        unit_cost = float(pl.get("unit_cost", 100)); target = float(pl.get("target_price", 250))
        return {"unit_cost": unit_cost, "target_price": target, "gross_margin_pct": round((target - unit_cost) / target * 100, 1)}
    if task == "payment_status":
        return {"payment_status": pl.get("payment_status", "authorized"), "provider": "simulated-psp"}
    if task == "engagement_estimate":
        n = len(pl.get("processes", [])) or 1
        return {"price": 18000 + n * 9500, "currency": "USD"}
    return {}


def a_legal(p, task, c, m):
    return {"checklist": ["KVKK/GDPR data processing addendum", "IP ownership clause", "SLA & liability cap", "Confidentiality"],
            "issues_found": 0 if m["seed"] % 5 else 1, "human_review_required": True}


def a_sales(p, task, c, m):
    price = c["ctx"].get("Finance Agent", {}).get("price", 0)
    return {"quote_total": price, "upsell": ["AI Assistant add-on", "24/7 support plan"] if price > 30000 else ["Support plan"], "valid_days": 30}


def a_rnd(p, task, c, m):
    if task == "tech_scan":
        return {"technologies": ["event-driven automation", "LLM agents with tool calling", "process mining"]}
    return {"feasibility_score": 60 + m["seed"] % 35, "risks": ["supply-chain lead time", "certification"], "prototype_weeks": 6 + m["seed"] % 6}


def a_swe(p, task, c, m):
    if task == "solution_design":
        return {"architecture": "API-first modules + agent workers + event bus", "components": 5 + m["seed"] % 4}
    return {"effort_person_weeks": 12 + m["seed"] % 20, "stack": ["TypeScript", "Python", "PostgreSQL"]}


def a_brand(p, task, c, m):
    name = c["payload"].get("name", "")
    clash = _q(p, "SELECT sku FROM product WHERE lower(name)=lower(?)", (name,))
    return {"name_available": not clash, "tone": "professional, minimal"}


def a_marketing(p, task, c, m):
    return {"channels": ["LinkedIn", "Search ads", "Partner webinars"], "budget": 5000 + (m["seed"] % 10) * 1000,
            "note": "campaign is a draft; external publishing requires approval"}


def a_product(p, task, c, m):
    return {"launch_readiness": "ready" if c["ctx"].get("Research & Development Agent", {}).get("feasibility_score", 0) > 65 else "needs pilot",
            "launch_quarter": "Q2-2027"}


def a_ecom(p, task, c, m):
    pl = c["payload"]
    prod = _q(p, "SELECT p.id,p.sku,p.price,i.on_hand,i.reserved FROM product p LEFT JOIN inventory i ON i.product_id=p.id WHERE p.sku=?", (pl.get("sku"),))
    if not prod:
        return {"available": False, "reason": "unknown sku"}
    pr = prod[0]
    free = (pr["on_hand"] or 0) - (pr["reserved"] or 0) if pr["on_hand"] is not None else 10 ** 6
    return {"product_id": pr["id"], "unit_price": pr["price"], "available": free >= int(pl.get("qty", 1)), "free_stock": free}


def a_proc(p, task, c, m):
    free = c["ctx"].get("E-Commerce Agent", {}).get("free_stock", 999)
    return {"reorder_suggested": free < 10, "suggested_qty": 50 if free < 10 else 0, "note": "purchase order is a draft only"}


def a_support(p, task, c, m):
    return {"message_draft": "Your order has been received and is being processed.", "channel": "e-mail (simulated)"}


def a_analytics(p, task, c, m):
    rev = p.con.execute("SELECT COALESCE(SUM(amount),0) FROM invoice WHERE status='paid'").fetchone()[0]
    orders = p.con.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    util = p.con.execute("SELECT AVG(utilization) FROM employee").fetchone()[0]
    active = p.con.execute("SELECT COUNT(*) FROM project WHERE status='active'").fetchone()[0]
    low = _q(p, "SELECT p.sku, i.on_hand-i.reserved AS free FROM inventory i JOIN product p ON p.id=i.product_id WHERE i.on_hand-i.reserved < 10")
    return {"revenue_paid": rev, "orders": orders, "avg_utilization": round(util, 2), "active_projects": active, "low_stock": low}


def a_itops(p, task, c, m):
    return {"queue_depth": p.queue.depth(QUEUE), "dlq_depth": p.queue.depth(QUEUE + "-dlq"), "model_calls": p.model.calls, "status": "healthy"}


def a_hr(p, task, c, m):
    rows = _q(p, "SELECT dept, COUNT(*) n, ROUND(AVG(utilization),2) u FROM employee GROUP BY dept ORDER BY u DESC LIMIT 3")
    return {"most_loaded_departments": rows, "note": "aggregated only — no individual salary data exposed"}


def a_report(p, task, c, m):
    k = c["ctx"].get("Data Analytics Agent", {})
    risks = []
    if k.get("avg_utilization", 0) > 0.7:
        risks.append("Workforce utilisation above 70% — delivery risk")
    if k.get("low_stock"):
        risks.append(f"{len(k['low_stock'])} physical SKU(s) below safety stock")
    return {"headline": f"Paid revenue {k.get('revenue_paid', 0):,.0f} USD across {k.get('orders', 0)} orders", "risks": risks or ["No critical risks"],
            "citations": ["invoice", "orders", "employee", "inventory"]}


AGENT_LOGIC = {
    "Central Orchestrator Agent": a_orchestrator, "Supervisor Agent": a_supervisor, "Security and Policy Validation Agent": a_security,
    "CRM Agent": a_crm, "Digital Transformation Agent": a_dtx, "Resource Planning Agent": a_resource, "Project Management Agent": a_pm,
    "Finance Agent": a_finance, "Legal & Compliance Agent": a_legal, "Sales & Upselling Agent": a_sales, "Research & Development Agent": a_rnd,
    "Software Engineering Agent": a_swe, "Branding Agent": a_brand, "Marketing Agent": a_marketing, "Product Management Agent": a_product,
    "E-Commerce Agent": a_ecom, "Procurement Agent": a_proc, "Customer Support Agent": a_support, "Data Analytics Agent": a_analytics,
    "IT Operations Agent": a_itops, "HR Agent": a_hr, "Reporting Agent": a_report,
}


# ====================================================================== proposals (AI) vs executors (deterministic)
def prop_A(p, pl, ctx):
    total = ctx["Finance Agent"]["price"]
    return {"action": "issue_quote", "amount": total, "summary": f"Quote {total:,.0f} USD for {pl.get('customer_name')} ({pl.get('duration_months', 4)} months)",
            "customer": pl.get("customer_name"), "team": ctx["Resource Planning Agent"]["team"], "plan": ctx["Project Management Agent"]["phases"]}


def prop_B(p, pl, ctx):
    return {"action": "launch_product", "amount": float(pl.get("target_price", 0)), "summary": f"Launch '{pl.get('name')}' at {pl.get('target_price')} USD",
            "name": pl.get("name"), "type": pl.get("type", "Physical"), "unit_cost": pl.get("unit_cost", 100), "price": pl.get("target_price", 250)}


def prop_C(p, pl, ctx):
    e = ctx["E-Commerce Agent"]
    if not e.get("available"):
        return {"action": "fulfil_order", "invalid": f"insufficient stock or unknown sku ({e.get('reason', 'stock')})", "summary": "order cannot be fulfilled"}
    if ctx["Finance Agent"]["payment_status"] != "authorized":
        return {"action": "fulfil_order", "invalid": "payment not authorized", "summary": "payment failed"}
    total = e["unit_price"] * int(pl.get("qty", 1))
    action = "approve_large_order" if total >= APPROVAL_RULES["approve_large_order"][1] else "fulfil_order"
    return {"action": action, "amount": total, "summary": f"Order {pl.get('qty')}× {pl.get('sku')} = {total:,.0f} USD",
            "product_id": e["product_id"], "qty": int(pl.get("qty", 1)), "customer_id": pl.get("customer_id", 19), "key": pl.get("order_key")}


def prop_D(p, pl, ctx):
    price = ctx["Finance Agent"]["price"]
    return {"action": "sign_engagement", "amount": price, "summary": f"Digital transformation engagement for {pl.get('client')} — {price:,.0f} USD",
            "client": pl.get("client"), "opportunities": ctx["Digital Transformation Agent"]["processes"]}


def prop_E(p, pl, ctx):
    r = ctx["Reporting Agent"]
    return {"action": "publish_board_report", "amount": 0, "summary": "Executive KPI & risk report ready for review", "report": r, "kpis": ctx["Data Analytics Agent"]}


PROPOSALS = {"A": prop_A, "B": prop_B, "C": prop_C, "D": prop_D, "E": prop_E}


def ex_quote(p, wid, prop):
    cur = p.con.execute("SELECT id FROM customer WHERE name=?", (prop["customer"],)).fetchone()
    cid = cur["id"] if cur else p.con.execute("INSERT INTO customer(name,type,industry,owner_dept,lifetime_value) VALUES (?,?,?,?,?)",
                                              (prop["customer"], "B2B", "Unknown", "SAL", 0)).lastrowid
    pid = p.con.execute("INSERT INTO project(name,customer_id,owner_dept,budget,status,progress) VALUES (?,?,?,?,?,?)",
                        (f"{prop['customer']} engagement", cid, "PMO", prop["amount"], "planning", 0)).lastrowid
    p.con.execute("INSERT INTO invoice(ref,amount,status,created) VALUES (?,?,?,?)", (f"QUOTE-{wid}", prop["amount"], "quote", now()))
    p.con.commit()
    uri = p.storage.put(f"quotes/{wid}.json", json.dumps(prop, indent=2, default=str).encode())
    return {"customer_id": cid, "project_id": pid, "quote_document": uri}


def ex_launch(p, wid, prop):
    sku = "NEW-" + wid[-6:].upper()
    pid = p.con.execute("INSERT INTO product(sku,name,type,owner_dept,price,unit_cost,stage) VALUES (?,?,?,?,?,?,?)",
                        (sku, prop["name"], prop["type"], "PRD", float(prop["price"]), float(prop["unit_cost"]), "ready_for_sale")).lastrowid
    if prop["type"] == "Physical":
        p.con.execute("INSERT INTO inventory VALUES (?,?,?)", (pid, 0, 0))
    p.con.commit()
    return {"product_id": pid, "sku": sku, "stage": "ready_for_sale"}


def ex_order(p, wid, prop):
    key = prop.get("key") or wid
    if p.con.execute("SELECT id FROM orders WHERE idempotency_key=?", (key,)).fetchone():
        return {"duplicate": True}
    p.con.execute("UPDATE inventory SET reserved = reserved + ? WHERE product_id=?", (prop["qty"], prop["product_id"]))
    oid = p.con.execute("INSERT INTO orders(customer_id,product_id,qty,total,status,idempotency_key,created) VALUES (?,?,?,?,?,?,?)",
                        (prop["customer_id"], prop["product_id"], prop["qty"], prop["amount"], "paid", key, now())).lastrowid
    p.con.execute("INSERT INTO invoice(ref,amount,status,created) VALUES (?,?,?,?)", (f"ORD-{oid}", prop["amount"], "paid", now()))
    p.con.commit()
    p.bus.publish("order.paid", {"order_id": oid})
    return {"order_id": oid, "logistics_label": f"SIM-TRACK-{oid:05d}", "ledger": f"ORD-{oid}"}


def ex_engagement(p, wid, prop):
    uri = p.storage.put(f"sow/{wid}.json", json.dumps(prop, indent=2, default=str).encode())
    return {"statement_of_work": uri, "status": "sent for e-signature (simulated)"}


def ex_report(p, wid, prop):
    uri = p.storage.put(f"reports/{wid}.json", json.dumps(prop, indent=2, default=str).encode())
    return {"report_document": uri}


EXECUTORS = {"issue_quote": ex_quote, "launch_product": ex_launch, "fulfil_order": ex_order, "approve_large_order": ex_order,
             "sign_engagement": ex_engagement, "publish_board_report": ex_report}
