"""SQLite schema + SYNTHETIC enterprise seed data (no real company data)."""
from __future__ import annotations

import json
import random
import sqlite3

DEPARTMENTS = [
    # code, name, category, agent
    ("SWE", "Software Engineering & AI", "Core Business", "Software Engineering Agent"),
    ("PRD", "Product Development & R&D", "Core Business", "Product Management Agent"),
    ("DTX", "Digital Transformation & Business Solutions", "Core Business", "Digital Transformation Agent"),
    ("B2B", "B2B Consulting & Technology Services", "Core Business", "Resource Planning Agent"),
    ("MKT", "Marketing & Branding", "Core Business", "Marketing Agent"),
    ("ECM", "E-Commerce & Retail", "Core Business", "E-Commerce Agent"),
    ("SAL", "Sales, Upselling & CRM", "Core Business", "Sales & Upselling Agent"),
    ("PMO", "Project Management Office & Delivery", "Core Business", "Project Management Agent"),
    ("HRM", "Human Resources & Talent Management", "Corporate", "HR Agent"),
    ("FIN", "Finance & Accounting", "Corporate", "Finance Agent"),
    ("LEG", "Legal & Compliance", "Corporate", "Legal & Compliance Agent"),
    ("PRC", "Procurement & Supply Chain", "Corporate", "Procurement Agent"),
    ("SUP", "Customer Support & Customer Success", "Corporate", "Customer Support Agent"),
    ("ADM", "Corporate Administration & Operations", "Corporate", "Reporting Agent"),
    ("MAI", "Multi-Agent AI Infrastructure", "Shared Technology Core", "Central Orchestrator Agent"),
    ("CLD", "Cloud Infrastructure", "Shared Technology Core", "IT Operations Agent"),
    ("DAT", "Data Engineering & Business Analytics", "Shared Technology Core", "Data Analytics Agent"),
    ("SEC", "Cybersecurity & Identity Management", "Shared Technology Core", "Security and Policy Validation Agent"),
    ("OPS", "IT Operations & DevOps", "Shared Technology Core", "IT Operations Agent"),
    ("API", "API Management & External Integrations", "Shared Technology Core", "Supervisor Agent"),
]

AGENTS = [
    # name, layer, tool scopes (read-only unless marked), risk ceiling
    ("Central Orchestrator Agent", "control", ["workflow.plan"], "none"),
    ("Supervisor Agent", "control", ["workflow.review"], "none"),
    ("Security and Policy Validation Agent", "control", ["policy.evaluate"], "none"),
    ("Software Engineering Agent", "specialist", ["backlog.read", "repo.read"], "low"),
    ("Product Management Agent", "specialist", ["product.read", "roadmap.draft"], "low"),
    ("Research & Development Agent", "specialist", ["knowledge.search"], "low"),
    ("Digital Transformation Agent", "specialist", ["process.analyze", "knowledge.search"], "low"),
    ("Marketing Agent", "specialist", ["campaign.draft"], "medium"),
    ("Branding Agent", "specialist", ["brand.check"], "low"),
    ("E-Commerce Agent", "specialist", ["inventory.read", "order.read", "inventory.reserve*"], "medium"),
    ("Sales & Upselling Agent", "specialist", ["crm.read", "quote.draft"], "high"),
    ("CRM Agent", "specialist", ["crm.read"], "low"),
    ("Project Management Agent", "specialist", ["project.read", "plan.draft"], "low"),
    ("Resource Planning Agent", "specialist", ["employee.skills.read", "capacity.read"], "low"),
    ("HR Agent", "specialist", ["employee.read.masked"], "high"),
    ("Finance Agent", "specialist", ["finance.read", "price.calculate"], "high"),
    ("Legal & Compliance Agent", "specialist", ["contract.review"], "high"),
    ("Procurement Agent", "specialist", ["supplier.read", "po.draft"], "high"),
    ("Customer Support Agent", "specialist", ["ticket.read", "reply.draft"], "medium"),
    ("Data Analytics Agent", "specialist", ["kpi.read"], "low"),
    ("Reporting Agent", "specialist", ["report.draft"], "low"),
    ("IT Operations Agent", "specialist", ["metrics.read", "incident.draft"], "medium"),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS department(code TEXT PRIMARY KEY, name TEXT, category TEXT, agent TEXT, headcount INT, budget REAL);
CREATE TABLE IF NOT EXISTS agent(name TEXT PRIMARY KEY, layer TEXT, tools TEXT, risk TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS employee(id INTEGER PRIMARY KEY, name TEXT, dept TEXT, role TEXT, skills TEXT, utilization REAL, salary REAL);
CREATE TABLE IF NOT EXISTS customer(id INTEGER PRIMARY KEY, name TEXT, type TEXT, industry TEXT, owner_dept TEXT, lifetime_value REAL);
CREATE TABLE IF NOT EXISTS product(id INTEGER PRIMARY KEY, sku TEXT UNIQUE, name TEXT, type TEXT, owner_dept TEXT, price REAL, unit_cost REAL, stage TEXT);
CREATE TABLE IF NOT EXISTS inventory(product_id INT PRIMARY KEY, on_hand INT, reserved INT);
CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, customer_id INT, product_id INT, qty INT, total REAL, status TEXT, idempotency_key TEXT UNIQUE, created TEXT);
CREATE TABLE IF NOT EXISTS project(id INTEGER PRIMARY KEY, name TEXT, customer_id INT, owner_dept TEXT, budget REAL, status TEXT, progress INT);
CREATE TABLE IF NOT EXISTS invoice(id INTEGER PRIMARY KEY, ref TEXT, amount REAL, status TEXT, created TEXT);
CREATE TABLE IF NOT EXISTS workflow_run(id TEXT PRIMARY KEY, scenario TEXT, title TEXT, status TEXT, started_by TEXT, input TEXT, output TEXT, steps TEXT, created TEXT, updated TEXT, idempotency_key TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS agent_execution(id INTEGER PRIMARY KEY, workflow_id TEXT, agent TEXT, status TEXT, attempts INT, tokens INT, output TEXT, created TEXT);
CREATE TABLE IF NOT EXISTS approval_request(id INTEGER PRIMARY KEY, workflow_id TEXT, action TEXT, risk TEXT, required_role TEXT, summary TEXT, status TEXT, decided_by TEXT, created TEXT, decided TEXT);
CREATE TABLE IF NOT EXISTS notification(id INTEGER PRIMARY KEY, recipient_role TEXT, message TEXT, created TEXT);
CREATE TABLE IF NOT EXISTS audit_log(id INTEGER PRIMARY KEY, ts TEXT, actor TEXT, action TEXT, resource TEXT, detail TEXT, prev_hash TEXT, hash TEXT);
"""


def connect(path: str) -> sqlite3.Connection:
    con = sqlite3.connect(path, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def seed(con: sqlite3.Connection) -> None:
    if con.execute("SELECT COUNT(*) FROM department").fetchone()[0]:
        return
    rnd = random.Random(26)  # deterministic synthetic data
    for code, name, cat, agent in DEPARTMENTS:
        con.execute("INSERT INTO department VALUES (?,?,?,?,?,?)",
                    (code, name, cat, agent, rnd.randint(4, 30), rnd.randint(8, 60) * 10000))
    for name, layer, tools, risk in AGENTS:
        con.execute("INSERT INTO agent VALUES (?,?,?,?,?)", (name, layer, json.dumps(tools), risk, "ready"))
    first = ["Ada", "Deniz", "Elif", "Mert", "Can", "Ece", "Kerem", "Selin", "Arda", "Zeynep", "Bora", "Defne", "Emre", "Lale", "Onur", "Nil"]
    last = ["Yilmaz", "Kaya", "Demir", "Celik", "Aydin", "Ozturk", "Arslan", "Dogan"]
    skills = ["python", "react", "aws", "data", "ml", "pm", "design", "sales", "finance", "legal", "devops", "security"]
    for i in range(1, 121):
        d = DEPARTMENTS[i % len(DEPARTMENTS)][0]
        con.execute("INSERT INTO employee VALUES (?,?,?,?,?,?,?)",
                    (i, f"{rnd.choice(first)} {rnd.choice(last)}", d, rnd.choice(["Engineer", "Specialist", "Lead", "Analyst", "Manager"]),
                     ",".join(rnd.sample(skills, 3)), round(rnd.uniform(0.35, 0.98), 2), rnd.randint(40, 140) * 1000))
    inds = ["Retail", "Manufacturing", "Healthcare", "Logistics", "Banking", "Education", "Energy"]
    for i in range(1, 31):
        con.execute("INSERT INTO customer VALUES (?,?,?,?,?,?)",
                    (i, f"Synthetic Client {i:02d} Ltd." if i <= 18 else f"Retail Customer {i:02d}", "B2B" if i <= 18 else "B2C",
                     rnd.choice(inds), "SAL", rnd.randint(5, 400) * 1000))
    prods = [("SAAS-CRM", "BlueCRM SaaS (seat/yr)", "SaaS", "PRD", 480, 120, "launched"),
             ("SAAS-AIA", "AI Assistant add-on", "SaaS", "SWE", 240, 70, "launched"),
             ("HW-EDGE1", "Edge AI Gateway device", "Physical", "PRD", 1290, 610, "launched"),
             ("HW-SENS", "Smart Sensor Kit", "Physical", "PRD", 189, 74, "launched"),
             ("SRV-DTX", "Digital Transformation Assessment", "Service", "DTX", 18000, 9500, "launched"),
             ("SRV-TEAM", "Dedicated Dev Team (month)", "Service", "B2B", 42000, 29000, "launched"),
             ("SRV-MKT", "Branding Package", "Service", "MKT", 7500, 3100, "launched"),
             ("HW-KIOSK", "Self-service Kiosk", "Physical", "PRD", 3400, 1900, "pilot")]
    for i, p in enumerate(prods, 1):
        con.execute("INSERT INTO product VALUES (?,?,?,?,?,?,?,?)", (i, *p))
        if p[2] == "Physical":
            con.execute("INSERT INTO inventory VALUES (?,?,?)", (i, rnd.randint(3, 60), 0))
    for i in range(1, 9):
        con.execute("INSERT INTO project VALUES (?,?,?,?,?,?,?)",
                    (i, f"Project {['Atlas','Nova','Orion','Vega','Lyra','Draco','Hydra','Pyxis'][i-1]}", rnd.randint(1, 18),
                     rnd.choice(["PMO", "DTX", "SWE", "B2B"]), rnd.randint(5, 90) * 10000, rnd.choice(["planning", "active", "active", "closing"]), rnd.randint(5, 95)))
    for i in range(1, 25):
        cid, pid = rnd.randint(19, 30), rnd.choice([1, 2, 3, 4])
        price = prods[pid - 1][4]
        q = rnd.randint(1, 4)
        con.execute("INSERT INTO orders(customer_id,product_id,qty,total,status,idempotency_key,created) VALUES (?,?,?,?,?,?,?)",
                    (cid, pid, q, price * q, rnd.choice(["delivered", "shipped", "paid"]), f"seed-{i}", f"2026-11-{(i % 28) + 1:02d}"))
        con.execute("INSERT INTO invoice(ref,amount,status,created) VALUES (?,?,?,?)", (f"ORD-{i}", price * q, "paid", f"2026-11-{(i % 28) + 1:02d}"))
    con.commit()
