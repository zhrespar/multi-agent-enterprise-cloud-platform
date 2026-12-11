"""Hand-laid (explicit coordinate) SVG diagrams for the key architecture views.
Rendered to PNG with headless Google Chrome.  Run: python3 hand_diagrams.py
"""
import base64, os, subprocess, html

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "deliverables", "02_Architecture_Diagrams")
ICONS = os.path.join(HERE, "icons")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
NAVY, MID, LIGHT, PALE, GRAY, LGRAY, GREEN = "#1F3A5F", "#4A6FA5", "#DCE7F3", "#F3F7FB", "#6B7280", "#D1D5DB", "#EEF5EC"


def esc(t):
    return html.escape(t, quote=True)


class SVG:
    def __init__(self, w, h, title):
        self.w, self.h, self.parts = w, h, []
        self.text(24, 34, title, 20, NAVY, bold=True)

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, t, size=12, color="#111827", bold=False, anchor="start", italic=False):
        lines = t.split("\n")
        for i, ln in enumerate(lines):
            fw = ' font-weight="700"' if bold else ""
            fs = ' font-style="italic"' if italic else ""
            self.add(f'<text x="{x}" y="{y + i * size * 1.25}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{fw}{fs}>{esc(ln)}</text>')

    def group(self, x, y, w, h, label, fill=PALE, stroke=MID, dashed=False, lsize=13, lcolor=NAVY, icon=None):
        da = ' stroke-dasharray="6 4"' if dashed else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.4"{da}/>')
        tx = x + 12
        if icon:
            self.img(icon, x + 8, y + 6, 22); tx = x + 36
        self.text(tx, y + 22, label, lsize, lcolor, bold=True)

    def img(self, key, x, y, s):
        b = base64.b64encode(open(os.path.join(ICONS, key + ".png"), "rb").read()).decode()
        self.add(f'<image x="{x}" y="{y}" width="{s}" height="{s}" href="data:image/png;base64,{b}"/>')

    def box(self, x, y, w, h, title, sub="", fill="white", stroke=MID, tcolor="#111827", size=12, bold=True, dashed=False, shape="rect"):
        da = ' stroke-dasharray="5 3"' if dashed else ""
        if shape == "cyl":
            e = 8
            self.add(f'<path d="M{x},{y+e} a{w/2},{e} 0 0,0 {w},0 a{w/2},{e} 0 0,0 {-w},0 v{h-2*e} a{w/2},{e} 0 0,0 {w},0 v{-(h-2*e)}" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>')
        elif shape == "oct":
            c = 12
            self.add(f'<polygon points="{x+c},{y} {x+w-c},{y} {x+w},{y+c} {x+w},{y+h-c} {x+w-c},{y+h} {x+c},{y+h} {x},{y+h-c} {x},{y+c}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
        else:
            self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.3"{da}/>')
        n = 1 + (sub.count("\n") + 1 if sub else 0)
        ty = y + h / 2 - (n - 1) * 7 + 4
        self.text(x + w / 2, ty, title, size, tcolor, bold=bold, anchor="middle")
        if sub:
            self.text(x + w / 2, ty + 15, sub, size - 2, GRAY if tcolor == "#111827" else "#E5E7EB", anchor="middle")
        return (x, y, w, h)

    def ibox(self, x, y, key, title, sub="", w=118):
        """AWS icon node: icon on top, title, subtitle."""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="86" rx="7" fill="white" stroke="{LGRAY}" stroke-width="1"/>')
        self.img(key, x + w / 2 - 18, y + 6, 36)
        self.text(x + w / 2, y + 58, title, 11.5, "#111827", bold=True, anchor="middle")
        if sub:
            self.text(x + w / 2, y + 74, sub, 9.5, GRAY, anchor="middle")
        return (x, y, w, 86)

    def arrow(self, pts, label="", dashed=False, color=MID, lpos=None, both=False, lsize=10, width=1.5):
        d = "M" + " L".join(f"{a},{b}" for a, b in pts)
        da = ' stroke-dasharray="6 4"' if dashed else ""
        ms = ' marker-start="url(#arrs)"' if both else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{da} marker-end="url(#arr)"{ms}/>')
        if label:
            if lpos is None:
                i = len(pts) // 2
                (x1, y1), (x2, y2) = pts[i - 1], pts[i]
                lx, ly = (x1 + x2) / 2, (y1 + y2) / 2
            else:
                lx, ly = lpos
            wv = len(label) * lsize * 0.56 + 8
            self.add(f'<rect x="{lx - wv/2}" y="{ly - lsize + 1}" width="{wv}" height="{lsize + 5}" rx="3" fill="white" opacity="0.92"/>')
            self.text(lx, ly + 2, label, lsize, "#374151", anchor="middle")

    def badge(self, x, y, n):
        self.add(f'<circle cx="{x}" cy="{y}" r="10" fill="{NAVY}"/>')
        self.text(x, y + 4, str(n), 11, "white", bold=True, anchor="middle")

    def save(self, name):
        defs = (f'<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                f'<path d="M0,0 L10,5 L0,10 z" fill="{MID}"/></marker>'
                f'<marker id="arrs" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                f'<path d="M0,0 L10,5 L0,10 z" fill="{MID}"/></marker></defs>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
               f'font-family="Helvetica, Arial, sans-serif">{defs}<rect width="100%" height="100%" fill="white"/>' + "".join(self.parts) + "</svg>")
        p = os.path.join(OUT, name + ".svg"); open(p, "w").write(svg)
        h = os.path.join(HERE, "dot", name + ".html")
        open(h, "w").write(f'<html><body style="margin:0">{svg}</body></html>')
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", f"--window-size={self.w},{self.h}",
                        "--force-device-scale-factor=2.5", f"--screenshot={os.path.join(OUT, name + '.png')}", "file://" + h],
                       check=True, capture_output=True)
        print("ok", name)


# ============================================================ 02 Overall system architecture
def overall():
    s = SVG(1600, 1060, "Overall System Architecture — logical layers and primary data flow (target production design)")
    X0, W = 30, 1290
    # band 1 users
    s.group(X0, 52, W, 70, "Users & Channels", fill="white")
    for i, (t, sb) in enumerate([("Employees", "20 departments"), ("Managers / Executives", "approvals, KPIs"), ("B2B clients", "portal, quotes"),
                                 ("Retail customers", "e-commerce"), ("Partners / external APIs", "PSP, carriers, ERP")]):
        s.box(X0 + 170 + i * 222, 62, 200, 52, t, sb, fill=NAVY, stroke=NAVY, tcolor="white", size=12)
    # band 2 access
    s.group(X0, 136, W, 92, "1 · Access & Edge", fill=PALE)
    s.box(X0 + 170, 164, 250, 52, "Web SPA (React, TypeScript)", "static assets on CDN")
    s.box(X0 + 450, 164, 300, 52, "API Edge", "TLS · WAF · JWT validation · throttling")
    s.box(X0 + 780, 164, 230, 52, "Identity Provider (OIDC)", "SSO · MFA · groups → roles")
    s.box(X0 + 1040, 164, 230, 52, "Partner API", "OAuth2 client credentials")
    # band 3 business domain services
    s.group(X0, 242, W, 196, "2 · Business Domain Services (modular monolith: one bounded context per department, schema-per-domain)", fill=PALE)
    core = ["Software Eng. & AI", "Product & R&D", "Digital Transformation", "B2B Consulting", "Marketing & Branding", "E-Commerce & Retail", "Sales & CRM", "PMO & Delivery"]
    corp = ["HR & Talent", "Finance & Accounting", "Legal & Compliance", "Procurement & SCM", "Support & Success", "Corporate Admin"]
    s.text(X0 + 14, 290, "Core business", 11, GRAY, bold=True)
    for i, c in enumerate(core):
        s.box(X0 + 120 + i * 146, 274, 138, 32, c, fill=LIGHT, size=10.5)
    s.text(X0 + 14, 340, "Corporate", 11, GRAY, bold=True)
    for i, c in enumerate(corp):
        s.box(X0 + 120 + i * 146, 324, 138, 32, c, fill="white", size=10.5)
    s.text(X0 + 14, 400, "Platform", 11, GRAY, bold=True)
    for i, (c, sb) in enumerate([("Policy & Approval", "RBAC/ABAC · HITL"), ("Document service", "upload · classify"), ("Notification", "e-mail · in-app"),
                                 ("Integration adapters", "outbox · idempotent"), ("Reporting / BI API", "read models")]):
        s.box(X0 + 120 + i * 234, 376, 222, 46, c, sb, fill="white", stroke=NAVY)
    # band 4 workflow
    s.group(X0, 452, 420, 150, "3 · Workflow & Messaging", fill=PALE)
    s.box(X0 + 15, 482, 390, 34, "Durable workflow engine", "", fill="white")
    s.text(X0 + 210, 530, "long-running processes · wait-for-approval · compensation", 9.5, GRAY, anchor="middle")
    s.box(X0 + 15, 542, 185, 44, "Task queues", "priority · DLQ")
    s.box(X0 + 220, 542, 185, 44, "Domain event bus", "pub/sub · rules")
    # band 5 multi agent
    s.group(X0 + 440, 452, W - 440, 150, "4 · Multi-Agent AI Layer (proposals only — state changes go through domain services)", fill=PALE)
    s.box(X0 + 455, 484, 190, 46, "Central Orchestrator", "plan · route · budget", fill=LIGHT, stroke=NAVY)
    s.box(X0 + 455, 542, 190, 46, "Supervisor", "quality gate · retries", fill=LIGHT, stroke=NAVY)
    s.box(X0 + 665, 484, 230, 104, "Specialist agent pool", "20 logical roles\n(config + prompt + tool scope)\nscaled on queue depth", fill="white")
    s.box(X0 + 915, 484, 170, 46, "Tool registry", "typed · scoped")
    s.box(X0 + 915, 542, 170, 46, "Knowledge / RAG", "ACL-filtered")
    s.box(X0 + 1100, 484, 175, 46, "Policy Validation", "Security agent", stroke=NAVY)
    s.box(X0 + 1100, 542, 175, 46, "Model gateway", "ModelProvider")
    # band 6 data
    s.group(X0, 616, W, 112, "5 · Data Platform (single owner per dataset, shared via APIs / read models — no shared write access)", fill=PALE)
    for i, (t, sb) in enumerate([("Relational SoR", "PostgreSQL · RLS"), ("Vector index", "pgvector"), ("Agent state", "key-value · TTL"),
                                 ("Documents", "object store · KMS"), ("Cache", "sessions · limits"), ("Analytics marts", "pseudonymised"), ("Audit log", "append-only, WORM")]):
        s.box(X0 + 20 + i * 181, 650, 168, 64, t, sb, shape="cyl", fill="white")
    # band 7 abstraction
    s.group(X0, 742, W, 74, "6 · Cloud Abstraction Interfaces (ports owned by the application)", fill=LIGHT)
    s.text(X0 + W / 2, 798, "StorageProvider · QueueProvider · EventBus · WorkflowEngine · ModelProvider · SecretStore · IdentityProvider · Telemetry (OpenTelemetry)", 12.5, NAVY, anchor="middle", bold=True)
    # band 8 providers
    s.box(X0, 832, 520, 60, "AWS reference implementation (target)", "eu-central-1 · ECS Fargate · RDS · S3 · SQS · Step Functions · Bedrock", fill=NAVY, stroke=NAVY, tcolor="white")
    s.box(X0 + 540, 832, 360, 60, "Local MVP adapters (implemented)", "SQLite · in-memory queue · mock model", fill="white", stroke=NAVY)
    s.box(X0 + 920, 832, 370, 60, "Azure / Google Cloud (future option)", "adapters + IaC to be written — not deployed", fill="white", dashed=True)
    # cross-cutting column
    cx = 1340
    s.group(cx, 52, 230, 840, "Cross-cutting", fill="white", dashed=True)
    for i, (t, sb) in enumerate([("IAM & least privilege", "roles per service"), ("Secrets & keys", "KMS · rotation"), ("Audit trail", "who · what · when · why"),
                                 ("Observability", "logs · metrics · traces"), ("FinOps", "tags · budgets · token cost"), ("CI/CD & IaC", "OpenTofu · signed images"), ("Backup & DR", "PITR · cross-region")]):
        s.box(cx + 15, 90 + i * 112, 200, 70, t, sb, fill=PALE)
    # flows
    s.arrow([(X0 + 295, 114), (X0 + 295, 164)]); s.badge(X0 + 275, 140, 1); s.text(X0 + 305, 152, "HTTPS", 10, "#374151")
    s.arrow([(X0 + 420, 190), (X0 + 450, 190)])
    s.arrow([(X0 + 780, 200), (X0 + 750, 200)], dashed=True); s.text(X0 + 765, 158, "JWKS", 9.5, GRAY, anchor="middle")
    s.arrow([(X0 + 600, 216), (X0 + 600, 274)]); s.badge(X0 + 580, 232, 2)
    s.arrow([(X0 + 210, 422), (X0 + 210, 482)]); s.badge(X0 + 190, 446, 3)
    s.arrow([(X0 + 107, 516), (X0 + 107, 542)])
    s.arrow([(X0 + 107, 586), (X0 + 107, 596), (X0 + 432, 596), (X0 + 432, 507), (X0 + 455, 507)]); s.badge(X0 + 300, 596, 4)
    s.arrow([(X0 + 550, 530), (X0 + 550, 542)])
    s.arrow([(X0 + 645, 565), (X0 + 665, 565)])
    s.arrow([(X0 + 895, 507), (X0 + 915, 507)]); s.arrow([(X0 + 895, 565), (X0 + 915, 565)])
    s.arrow([(X0 + 1085, 507), (X0 + 1100, 507)]); s.badge(X0 + 1092, 478, 5)
    s.arrow([(X0 + 1187, 484), (X0 + 1187, 445), (X0 + 250, 445), (X0 + 250, 422)], "", dashed=True)
    s.add(f'<rect x="{X0+700}" y="436" width="300" height="15" fill="white"/>'); s.text(X0 + 850, 448, "high-risk → approval request (no side effect)", 10, NAVY, italic=True, anchor="middle"); s.badge(X0 + 685, 445, 6)
    s.arrow([(X0 + 820, 588), (X0 + 820, 650)]); s.badge(X0 + 800, 620, 7)
    s.arrow([(X0 + 645, 728), (X0 + 645, 742)]); s.arrow([(X0 + 260, 816), (X0 + 260, 832)]); s.arrow([(X0 + 720, 816), (X0 + 720, 832)]); s.arrow([(X0 + 1100, 816), (X0 + 1100, 832)], dashed=True)
    # legend
    s.text(30, 920, "Numbered flow (Scenario A): 1 user request → 2 authenticated, authorised API call → 3 domain service persists request + outbox event and starts a workflow →", 11.5, "#374151")
    s.text(30, 940, "4 workflow enqueues an agent task → 5 agents use typed tools; every write-capable tool call is checked by the Policy Validation agent →", 11.5, "#374151")
    s.text(30, 960, "6 sensitive actions become approval requests for a human; only approved commands are executed by domain services → 7 agents read permission-filtered context and memory.", 11.5, "#374151")
    s.text(30, 990, "Legend:  solid arrow = request / data flow · dashed arrow = asynchronous or conditional flow · dashed box = not deployed / cross-cutting concern · navy = actors / implemented target.", 11, GRAY, italic=True)
    s.h = 1010
    s.save("02_overall_system_architecture")


# ============================================================ 03 AWS infrastructure
def aws():
    s = SVG(1640, 1120, "AWS Reference Infrastructure — Region eu-central-1 (Frankfurt), two Availability Zones (design only, not deployed)")
    # users / external
    s.box(20, 470, 120, 60, "Users", "browser · mobile", fill=NAVY, stroke=NAVY, tcolor="white")
    s.box(20, 900, 120, 60, "External partners", "PSP · carrier · e-mail", dashed=True)
    # edge
    s.group(160, 300, 160, 420, "Edge (global)", fill="white")
    s.ibox(181, 335, "Amazon-Route-53", "Route 53", "DNS · health checks")
    s.ibox(181, 450, "Amazon-CloudFront", "CloudFront", "CDN · TLS 1.2+")
    s.ibox(181, 565, "AWS-WAF", "AWS WAF", "+ Shield Standard")
    # AWS cloud / region
    s.group(340, 50, 1280, 1050, "AWS Cloud · Region eu-central-1", fill="white", stroke=NAVY, icon=None)
    s.img("Amazon-Route-53", 0, 0, 0) if False else None
    # identity & api row
    s.group(360, 85, 480, 120, "Identity & API (regional, managed)", fill=PALE)
    s.ibox(375, 112, "Amazon-Cognito", "Cognito", "OIDC · MFA · SSO")
    s.ibox(510, 112, "Amazon-API-Gateway", "API Gateway", "HTTP API · JWT", w=125)
    s.ibox(650, 112, "Amazon-Simple-Storage-Service", "S3 (web)", "SPA bucket · OAC", w=125)
    # VPC
    s.group(360, 225, 840, 690, "VPC 10.20.0.0/16 — no public IPs on workloads", fill="white", stroke=NAVY)
    for k, (azy, az) in enumerate([(260, "Availability Zone a"), (590, "Availability Zone b")]):
        s.group(375, azy, 810, 310, az, fill="#FAFBFD", stroke=GRAY, dashed=True, lsize=12, lcolor=GRAY)
        s.group(390, azy + 36, 150, 260, "Public subnet", fill=GREEN, stroke="#7A9A6E", lsize=11)
        s.box(405, azy + 120, 120, 54, "NAT Gateway", "egress allow-list")
        s.group(555, azy + 36, 400, 260, "Private app subnet", fill=LIGHT, lsize=11)
        s.ibox(570, azy + 70, "AWS-Fargate", "ECS Fargate", "api service", w=118)
        s.ibox(700, azy + 70, "AWS-Fargate", "ECS Fargate", "agent workers", w=118)
        s.ibox(830, azy + 70, "AWS-Fargate", "ECS Fargate", "integration wkrs", w=118)
        s.box(600, azy + 180, 348, 44, "Interface VPC endpoints (ENIs)", "Bedrock · SQS · Step Fn · Secrets · ECR · Logs · STS · EventBridge")
        s.box(600, azy + 236, 348, 44, "Gateway endpoints (route table)", "S3 · DynamoDB")
        s.group(970, azy + 36, 200, 260, "Private data subnet", fill=PALE, lsize=11)
        s.ibox(1011, azy + 66, "Amazon-RDS", "RDS PostgreSQL", "primary" if k == 0 else "sync standby")
        s.ibox(1011, azy + 176, "Amazon-ElastiCache", "ElastiCache", "primary" if k == 0 else "replica")
    # ALB spanning AZs
    s.add(f'<rect x="555" y="555" width="400" height="0" />')
    s.box(600, 548, 300, 36, "Internal Application Load Balancer (both AZs)", "", fill="white", stroke=NAVY, size=11)
    s.box(395, 548, 140, 36, "VPC Link", "", fill="white", stroke=NAVY, size=11)
    # regional services column
    s.group(1220, 85, 385, 830, "Regional managed services (reached via VPC endpoints)", fill=PALE)
    items = [("Amazon-Simple-Queue-Service", "SQS", "task queues + DLQ"), ("AWS-Step-Functions", "Step Functions", "Standard workflows"),
             ("Amazon-EventBridge", "EventBridge", "domain event bus"), ("Amazon-Bedrock", "Bedrock", "LLM + Guardrails"),
             ("Amazon-DynamoDB", "DynamoDB", "agent state · TTL"), ("Amazon-Simple-Storage-Service", "S3 (data)", "docs · reports · audit"),
             ("AWS-Lambda", "Lambda", "S3/event glue only"), ("Amazon-Simple-Notification-Service", "SNS", "ops alerts"),
             ("Amazon-Simple-Email-Service", "SES", "transactional e-mail")]
    for i, (k, t, sb) in enumerate(items):
        s.ibox(1240 + (i % 3) * 120, 120 + (i // 3) * 104, k, t, sb, w=112)
    s.text(1412, 450, "Flows inside the column", 11, NAVY, bold=True, anchor="middle")
    for j, t in enumerate(["EventBridge rule → starts Step Functions workflow", "Step Functions → SQS (task + task token)", "agent worker → SendTaskSuccess / Failure",
                           "S3 ObjectCreated → Lambda → EventBridge", "Step Functions failure → SNS → on-call", "approval: workflow waits (callback, ≤ 72 h)"]):
        s.text(1240, 474 + j * 20, "• " + t, 10.5, "#374151")
    s.group(1240, 610, 345, 285, "Security · Operations · FinOps (regional)", fill="white", dashed=True, lsize=12)
    ops = [("AWS-Key-Management-Service", "KMS", "CMKs"), ("AWS-Secrets-Manager", "Secrets Mgr", "rotation"), ("Amazon-CloudWatch", "CloudWatch", "+ X-Ray"),
           ("AWS-CloudTrail", "CloudTrail", "org trail"), ("Amazon-GuardDuty", "GuardDuty", "+ Security Hub"), ("AWS-Backup", "AWS Backup", "→ eu-west-1"),
           ("Amazon-Elastic-Container-Registry", "ECR", "signed images"), ("AWS-Budgets", "Budgets", "+ Cost Explorer"), ("AWS-Identity-and-Access-Management", "IAM", "task roles")]
    for i, (k, t, sb) in enumerate(ops):
        s.ibox(1250 + (i % 3) * 112, 640 + (i // 3) * 84, k, t, sb, w=106)
    # legend bottom
    s.text(360, 950, "Key routing decisions", 13, NAVY, bold=True)
    for j, t in enumerate([
        "CloudFront serves the SPA from S3 (Origin Access Control) and forwards /api/* to API Gateway (no API caching). WAF is attached to CloudFront.",
        "API Gateway HTTP API validates Cognito JWTs and throttles; a VPC Link reaches the internal ALB, which routes paths to ECS services in both AZs.",
        "Workloads have no public IPs. AWS APIs are reached through VPC endpoints; only integration workers use the NAT Gateways (egress allow-list).",
        "RDS PostgreSQL Multi-AZ (synchronous standby) holds business records + pgvector; ElastiCache has a replica in AZ-b. Lambda is used only for event glue."]):
        s.text(360, 974 + j * 20, f"{j+1}. " + t, 11, "#374151")
    # arrows
    s.arrow([(140, 490), (181, 380)], "DNS", lpos=(160, 420))
    s.arrow([(140, 500), (181, 493)], "HTTPS")
    s.arrow([(240, 565), (240, 536)], "inspect", dashed=True, lpos=(272, 552))
    s.arrow([(299, 470), (330, 470), (330, 80), (712, 80), (712, 112)], "static (OAC)", lpos=(560, 80))
    s.arrow([(299, 500), (345, 500), (345, 210), (572, 210), (572, 198)], "/api/*", lpos=(460, 214))
    s.arrow([(510, 150), (493, 150)], dashed=True)
    s.arrow([(80, 470), (80, 42), (434, 42), (434, 112)], "OIDC login (PKCE)", lpos=(260, 42))
    s.arrow([(600, 198), (600, 222), (547, 222), (547, 540), (465, 540), (465, 548)])
    s.arrow([(535, 566), (600, 566)])
    s.arrow([(620, 548), (620, 544), (585, 544), (585, 416)]); s.arrow([(630, 584), (630, 660)])
    s.arrow([(629, 330), (629, 322), (1000, 322), (1000, 370), (1011, 370)], "SQL / TLS 5432", lpos=(820, 322))
    s.arrow([(948, 462), (958, 462), (958, 424), (1210, 424), (1210, 300), (1240, 300)])
    s.arrow([(1129, 370), (1152, 370), (1152, 700), (1129, 700)], both=True); s.text(1158, 540, "sync", 10, "#374151")
    s.arrow([(889, 416), (889, 428), (527, 428)], "partner calls", dashed=True, lpos=(760, 428))
    s.arrow([(405, 420), (354, 420), (354, 930), (140, 930)], "allow-listed egress", dashed=True, lpos=(250, 930))
    s.save("03_aws_infrastructure_architecture")


# ============================================================ 04 Multi-agent architecture
def agents():
    s = SVG(1600, 1010, "Multi-Agent AI Architecture — orchestration, proposal/execution boundary and physical deployment")
    s.box(30, 60, 200, 50, "User request (UI / API)", "", fill=NAVY, stroke=NAVY, tcolor="white")
    s.box(250, 60, 200, 50, "Domain event", "EventBridge", fill=NAVY, stroke=NAVY, tcolor="white")
    s.box(470, 60, 200, 50, "Schedule", "e.g. weekly KPI report", fill=NAVY, stroke=NAVY, tcolor="white")
    s.box(160, 140, 380, 50, "Workflow engine (Step Functions)", "durable state · timeouts · approval wait · DLQ", fill="white", stroke=NAVY)
    s.box(160, 220, 380, 56, "Central Orchestrator Agent", "intent classification → plan as DAG → routing · token budget", fill=LIGHT, stroke=NAVY)
    s.box(160, 300, 380, 56, "Supervisor Agent", "fan-out/fan-in · output review · retry / re-plan / escalate", fill=LIGHT, stroke=NAVY)
    for x in (130, 350, 570):
        s.arrow([(x, 110), (350 if x != 350 else 350, 140)] if x == 350 else [(x, 110), (x if x < 350 else x, 125), (350, 140)])
    s.arrow([(350, 190), (350, 220)]); s.arrow([(350, 276), (350, 300)], "plan")
    # agent groups
    groups = [("Revenue & Market", ["Sales & Upselling", "CRM", "Marketing", "Branding", "E-Commerce", "Customer Support"]),
              ("Build & Deliver", ["Software Engineering", "Product Management", "Research & Development", "Digital Transformation", "Project Management", "Resource Planning"]),
              ("Corporate", ["HR", "Finance", "Legal & Compliance", "Procurement"]),
              ("Insight & Operations", ["Data Analytics", "Reporting", "IT Operations"])]
    gx = 30
    s.group(20, 380, 1060, 300, "AI PROPOSAL ZONE — specialist agents (read-only tools, structured JSON output, no direct side effects)", fill=PALE, stroke=MID, dashed=True, lsize=12)
    for gi, (g, ags) in enumerate(groups):
        x = 35 + gi * 262
        s.group(x, 415, 250, 252, g, fill="white", lsize=12)
        for i, a in enumerate(ags):
            s.box(x + 12, 445 + i * 36, 226, 30, a + " Agent", fill=LIGHT if gi < 2 else PALE, size=11)
    s.arrow([(350, 356), (350, 380)], "sub-tasks (parallel / sequential), each with task_id, deadline, idempotency key", lpos=(560, 372))
    # shared services
    s.group(1100, 60, 480, 420, "Shared agent services", fill="white")
    for i, (t, sb) in enumerate([("Tool registry", "typed JSON-schema tools · per-role scopes · rate limits"), ("Knowledge base / RAG", "pgvector · chunks tagged with department & classification"),
                                 ("Memory", "short-term: DynamoDB (TTL)  ·  long-term: curated facts"), ("Context manager", "token budget · summarisation · citation ids"),
                                 ("Model gateway (ModelProvider)", "Bedrock: small model default, large on demand · cache"), ("Execution ledger", "agent_execution: tokens, cost, latency, outcome")]):
        s.box(1115, 95 + i * 62, 450, 52, t, sb, fill=PALE)
    s.arrow([(1080, 520), (1090, 520), (1090, 300), (1100, 300)], "tool / RAG / model calls", lpos=(1150, 545))
    # policy and execution zone
    s.group(20, 700, 1560, 220, "EXECUTION ZONE — deterministic, authorised, audited", fill="white", stroke=NAVY, lsize=12)
    s.box(40, 740, 330, 80, "Security & Policy Validation Agent", "schema check · policy engine (risk tier, role, limits)\nprompt-injection & PII screening", fill=LIGHT, stroke=NAVY)
    s.box(430, 735, 230, 52, "Low risk → allowed", "e.g. draft, internal note", fill=PALE)
    s.box(430, 805, 230, 60, "High risk → approval request", "payment · contract · HR decision\nexternal message · external write", fill="white", stroke=NAVY)
    s.box(720, 800, 230, 70, "Human approver", "Approval Center · MFA step-up\napprove / edit / reject", shape="oct", stroke=NAVY)
    s.box(1010, 735, 300, 70, "Domain services (system of record)", "only component allowed to change state\nre-checks authorisation", fill=NAVY, stroke=NAVY, tcolor="white")
    s.box(1350, 735, 210, 70, "Audit log", "actor · agent · inputs hash\ndecision · result", shape="cyl")
    s.box(1010, 830, 300, 52, "Integration adapters", "outbox · idempotent · signed", fill="white")
    s.arrow([(550, 680), (550, 700), (205, 700), (205, 740)], "every write-capable tool call", lpos=(380, 700))
    s.arrow([(370, 760), (430, 760)]); s.arrow([(370, 800), (430, 830)])
    s.arrow([(660, 760), (1010, 760)], "execute")
    s.arrow([(660, 835), (720, 835)]); s.arrow([(950, 835), (980, 835), (980, 785), (1010, 785)], "approved", lpos=(985, 812))
    s.arrow([(1310, 770), (1350, 770)]); s.arrow([(1160, 805), (1160, 830)])
    s.arrow([(1100, 480), (1100, 600), (1160, 600), (1160, 735)], "read-only query APIs", dashed=True, lpos=(1160, 620))
    # physical deployment
    s.text(30, 945, "Physical deployment (logical role ≠ microservice): 22 logical roles run in 3 ECS services — agent-orchestrator (Orchestrator, Supervisor, Policy Validation; min 2 tasks),", 11.5, "#374151")
    s.text(30, 965, "agent-workers (all 19 specialist roles; a role = versioned config + prompt + tool scope + model choice; scaled 1–20 tasks on SQS backlog) and integration-workers (external I/O only).", 11.5, "#374151")
    s.text(30, 988, "Reliability: per-call timeout · 3 retries with exponential back-off + jitter · idempotency keys · DLQ after 3 receives · circuit breaker on the model gateway · graceful degradation to human queue.", 11.5, "#374151")
    s.h = 1005
    s.save("04_multi_agent_architecture")


# ============================================================ 06 Network & security
def network():
    s = SVG(1600, 900, "Network & Security Architecture — Zero Trust and defense in depth (5 control layers)")
    cols = [(20, 170, "Untrusted"), (210, 220, "L1 Edge"), (450, 230, "L2 Identity & API"), (700, 560, "L3 VPC (private network)"), (1280, 300, "L4 / L5 Data, detection & AI")]
    s.box(30, 400, 150, 70, "Internet", "users · bots · attackers", dashed=True)
    s.group(210, 60, 220, 620, "L1 · Edge", fill=PALE)
    s.box(225, 100, 190, 70, "CloudFront", "TLS 1.2+ · HSTS · OAC")
    s.box(225, 200, 190, 110, "AWS WAF", "AWS managed rule groups\n(OWASP common, SQLi, bad inputs)\nrate-based rule 2,000 req / 5 min / IP\nbot control (optional)")
    s.box(225, 340, 190, 60, "Shield Standard", "L3/L4 DDoS")
    s.box(225, 430, 190, 70, "Route 53", "DNSSEC · health checks")
    s.group(450, 60, 230, 620, "L2 · Identity & API", fill=PALE)
    s.box(465, 100, 200, 110, "Cognito / corporate IdP", "SAML/OIDC federation\nMFA: TOTP / WebAuthn\nshort-lived tokens (60 min)\ngroups → roles")
    s.box(465, 240, 200, 110, "API Gateway (HTTP API)", "JWT authorizer · scopes\nper-client throttling\nrequest size limits\naccess logs")
    s.box(465, 380, 200, 90, "Authorisation (in app)", "RBAC + ABAC:\nrole × department ×\nclassification × owner")
    s.box(465, 500, 200, 80, "Service identity", "IAM task roles\nservice JWT between services")
    s.group(700, 60, 560, 620, "L3 · VPC — segmented subnets & security groups", fill="white", stroke=NAVY)
    s.group(715, 95, 530, 90, "Public subnets (2 AZ)", fill=GREEN, stroke="#7A9A6E", lsize=11)
    s.box(735, 125, 220, 50, "NAT Gateway", "egress only, allow-listed domains")
    s.box(1000, 125, 225, 50, "No inbound from Internet", "no public IPs on workloads", fill="white", dashed=True)
    s.group(715, 200, 530, 260, "Private app subnets · SG-app", fill=LIGHT, lsize=11)
    s.box(735, 235, 230, 54, "internal ALB", "SG: 443 only from VPC Link")
    s.box(735, 305, 230, 54, "api service", "task role: own domain tables")
    s.box(990, 235, 235, 54, "agent workers", "NO DB credentials — tools via API")
    s.box(990, 305, 235, 54, "integration workers", "only service with NAT egress")
    s.box(735, 380, 490, 60, "VPC endpoints with endpoint policies", "Bedrock · SQS · S3 · DynamoDB · Secrets Manager · KMS · ECR · CloudWatch Logs · STS")
    s.group(715, 475, 530, 190, "Private data subnets · SG-data (no route to Internet)", fill=PALE, lsize=11)
    s.box(735, 510, 235, 70, "RDS PostgreSQL", "SG: 5432 from SG-app only\nTLS required · row-level security", shape="cyl")
    s.box(990, 510, 235, 70, "ElastiCache", "in-transit TLS · AUTH\nSG: 6379 from SG-app", shape="cyl")
    s.text(735, 610, "NACLs: deny all inbound from 0.0.0.0/0 to data subnets; flow logs to the security account.", 10.5, "#374151")
    s.text(735, 630, "Admin access: SSM Session Manager (no SSH, no bastion), just-in-time IAM Identity Center roles.", 10.5, "#374151")
    s.group(1280, 60, 300, 330, "L4 · Data protection & detection", fill="white", dashed=True)
    s.box(1295, 95, 270, 52, "KMS customer-managed keys", "separate keys: HR · Finance · Docs · Audit")
    s.box(1295, 157, 270, 44, "Secrets Manager", "automatic rotation · no secrets in code")
    s.box(1295, 211, 270, 52, "CloudTrail (org) → S3 Object Lock", "tamper-evident, 1-year+ retention")
    s.box(1295, 273, 270, 52, "GuardDuty · Security Hub", "IAM Access Analyzer · Config rules")
    s.box(1295, 335, 270, 44, "Macie (optional)", "PII discovery in S3")
    s.group(1280, 400, 300, 280, "L5 · AI-specific guardrails", fill="white", dashed=True)
    s.box(1295, 435, 270, 52, "Input isolation", "retrieved text tagged as data, not instructions")
    s.box(1295, 497, 270, 52, "Tool allow-list per agent role", "least-privilege scopes · risk tiers")
    s.box(1295, 559, 270, 52, "Output validation", "JSON schema · PII redaction · citations")
    s.box(1295, 621, 270, 44, "Bedrock Guardrails", "denied topics · sensitive info filters")
    s.arrow([(180, 435), (225, 135)], "", lpos=None); s.arrow([(180, 435), (225, 465)])
    s.arrow([(320, 200), (320, 170)], "", dashed=True)
    s.arrow([(415, 135), (440, 135), (440, 295), (465, 295)], "/api/*", lpos=(440, 215))
    s.arrow([(665, 295), (690, 295), (690, 262), (735, 262)], "VPC Link", lpos=(690, 240))
    s.arrow([(850, 289), (850, 305)]); s.arrow([(850, 359), (850, 380)], ""); s.arrow([(965, 332), (990, 332)])
    s.arrow([(990, 262), (965, 320)])
    s.arrow([(800, 359), (800, 370), (720, 370), (720, 545), (735, 545)], "SQL/TLS", lpos=(720, 470))
    s.arrow([(1107, 305), (1107, 290), (1250, 290), (1250, 150), (955, 150)], "egress", dashed=True, lpos=(1250, 220))
    s.text(20, 715, "Zero Trust principles applied", 13, NAVY, bold=True)
    for j, t in enumerate(["Never trust network location: every request carries an identity (user JWT or IAM role); every service re-checks authorisation, including agent tool calls.",
                           "Least privilege: one IAM task role per service, department-scoped database roles + PostgreSQL RLS, per-agent tool scopes; deny-by-default security groups.",
                           "Assume breach: segmented subnets, encrypted everything (TLS in transit, KMS at rest), immutable audit, continuous detection, short-lived credentials, rehearsed incident runbooks."]):
        s.text(20, 740 + j * 22, "• " + t, 11.5, "#374151")
    s.h = 820
    s.save("06_network_security_architecture")


# ============================================================ 09 Sequence
def sequence():
    A = ["Sales manager", "API / Domain svc", "Step Functions", "SQS", "Orchestrator", "Specialist agents", "Policy agent", "Bedrock", "Approval Center"]
    M = [(0, 1, "1  POST /b2b-requests (JWT)"), (1, 1, "2  validate · write row + outbox (1 tx)"), (1, 0, "3  202 Accepted + workflow_id", "r"),
         (1, 2, "4  StartExecution(name = idempotency key)"), (2, 3, "5  SendMessage(task, taskToken)"), (3, 4, "6  receive"),
         (4, 7, "7  plan request (JSON schema)"), (7, 4, "8  plan DAG", "r"), (4, 5, "9  fan-out: Sales · PMO · Resource · Finance"),
         (5, 1, "10  read-only tool calls (scoped)"), (5, 7, "11  reason / draft"), (5, 4, "12  structured results + evidence ids", "r"),
         (4, 6, "13  validate schema · policy · PII · price rules"), (6, 4, "14  risk = HIGH → approval required", "r"),
         (4, 2, "15  SendTaskSuccess(proposal)"), (2, 8, "16  create approval request (waitForTaskToken)"), (8, 0, "17  notify: proposal ready"),
         (0, 8, "18  approve (MFA step-up)"), (8, 2, "19  SendTaskSuccess(decision)"), (2, 1, "20  execute: create quote · PDF to S3"), (1, 0, "21  quote issued · audit event", "r")]
    colw, top, step = 168, 70, 36
    W = colw * len(A) + 40; H = top + 70 + step * len(M) + 40
    s = SVG(W, H, "Agent Communication Sequence — Scenario A: new B2B request → approved quote")
    xs = [40 + colw * i + colw / 2 for i in range(len(A))]
    for i, (x, a) in enumerate(zip(xs, A)):
        s.box(x - 75, top, 150, 40, a, fill=NAVY if i == 0 else LIGHT, stroke=NAVY if i == 0 else MID, tcolor="white" if i == 0 else "#111827", size=12)
        s.add(f'<line x1="{x}" y1="{top+40}" x2="{x}" y2="{H-20}" stroke="{LGRAY}" stroke-width="1.5"/>')
    def y(i): return top + 75 + i * step
    s.add(f'<rect x="20" y="{y(8)-20}" width="{W-40}" height="{step*4+8}" rx="8" fill="none" stroke="{MID}" stroke-dasharray="3 3"/>')
    s.text(W - 30, y(11) + 20, "par — each call: timeout, 3 retries (jittered back-off), failure → DLQ", 10.5, MID, anchor="end", italic=True)
    s.add(f'<rect x="20" y="{y(15)-20}" width="{W-40}" height="{step*4+8}" rx="8" fill="none" stroke="{NAVY}" stroke-dasharray="3 3"/>')
    s.text(W - 30, y(18) + 20, "workflow paused (max 72 h, then escalate) — no external side effect before approval", 10.5, NAVY, anchor="end", italic=True)
    for i, (a, b, t, *k) in enumerate(M):
        yy = y(i); dashed = bool(k)
        if a == b:
            x = xs[a]
            s.add(f'<path d="M{x},{yy-6} h30 v14 h-26" fill="none" stroke="{MID}" stroke-width="1.4" marker-end="url(#arr)"/>')
            s.text(x + 38, yy + 4, t, 11, "#111827")
            continue
        x1, x2 = xs[a], xs[b]
        x2a = x2 - 4 if x2 > x1 else x2 + 4
        s.arrow([(x1, yy), (x2a, yy)], dashed=dashed, color=GRAY if dashed else MID)
        s.text((x1 + x2) / 2, yy - 5, t, 11, "#111827", anchor="middle")
    s.save("09_agent_communication_sequence")


if __name__ == "__main__":
    overall(); aws(); agents(); network(); sequence()
