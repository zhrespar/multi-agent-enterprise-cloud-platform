"""Generates all architecture diagrams (SVG + PNG) for Group 26.
Palette: navy #1F3A5F, muted blue #4A6FA5, light blue #DCE7F3, pale #F3F7FB, gray #6B7280.
Run from the build/ folder:  python3 diagrams.py
"""
import base64, os, re, subprocess, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "deliverables", "02_Architecture_Diagrams")
os.makedirs(OUT, exist_ok=True)
ICONS = os.path.join(HERE, "icons")

NAVY, MID, LIGHT, PALE, GRAY, LGRAY = "#1F3A5F", "#4A6FA5", "#DCE7F3", "#F3F7FB", "#6B7280", "#E5E7EB"
FONT = "Helvetica"

HEAD = f'''
  graph [fontname="{FONT}" fontsize=13 fontcolor="{NAVY}" bgcolor="white" pad=0.3 nodesep=0.35 ranksep=0.5 labelloc=t labeljust=l];
  node  [fontname="{FONT}" fontsize=11 shape=box style="rounded,filled" fillcolor="{PALE}" color="{MID}" fontcolor="#111827" penwidth=1.2 margin="0.15,0.07"];
  edge  [fontname="{FONT}" fontsize=9 color="{MID}" fontcolor="{GRAY}" arrowsize=0.7 penwidth=1.1];
'''


def cluster(name, label, body, fill=PALE, color=MID, style="rounded,filled", dashed=False):
    st = style + (",dashed" if dashed else "")
    return f'subgraph cluster_{name} {{ label=<<B>{label}</B>>; style="{st}"; fillcolor="{fill}"; color="{color}"; fontsize=12; {body} }}\n'


def icon(key, title, sub=""):
    """HTML-like label with an official AWS icon."""
    s = f'<FONT POINT-SIZE="9" COLOR="{GRAY}">{sub}</FONT>' if sub else ""
    return (f'<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="1"><TR><TD FIXEDSIZE="TRUE" WIDTH="34" HEIGHT="34">'
            f'<IMG SRC="{key}.png" SCALE="TRUE"/></TD></TR><TR><TD><FONT POINT-SIZE="10"><B>{title}</B></FONT></TD></TR>'
            f'<TR><TD>{s}</TD></TR></TABLE>>')


def render(name, dot, engine="dot"):
    dot = dot.replace("¶", "\\n")
    src = os.path.join(HERE, "dot", name + ".dot")
    os.makedirs(os.path.dirname(src), exist_ok=True)
    open(src, "w").write(dot)
    png = os.path.join(OUT, name + ".png"); svg = os.path.join(OUT, name + ".svg")
    subprocess.run([engine, "-Tpng", "-Gdpi=220", src, "-o", png], cwd=ICONS, check=True)
    subprocess.run([engine, "-Tsvg", src, "-o", svg], cwd=ICONS, check=True)
    # embed icons in SVG so the file is self-contained
    txt = open(svg).read()
    def emb(m):
        p = os.path.join(ICONS, m.group(1))
        if os.path.exists(p):
            return 'xlink:href="data:image/png;base64,' + base64.b64encode(open(p, "rb").read()).decode() + '"'
        return m.group(0)
    txt = re.sub(r'xlink:href="([^"]+\.png)"', emb, txt)
    open(svg, "w").write(txt)
    print("ok", name)


# ---------------------------------------------------------------- 01 Enterprise business architecture
def d01():
    core = ["Software Engineering &amp; AI", "Product Development &amp; R&amp;D", "Digital Transformation &amp; Business Solutions",
            "B2B Consulting &amp; Technology Services", "Marketing &amp; Branding", "E-Commerce &amp; Retail",
            "Sales, Upselling &amp; CRM", "PMO &amp; Delivery"]
    corp = ["Human Resources &amp; Talent", "Finance &amp; Accounting", "Legal &amp; Compliance", "Procurement &amp; Supply Chain",
            "Customer Support &amp; Success", "Corporate Administration &amp; Operations"]
    tech = ["Multi-Agent AI Infrastructure", "Cloud Infrastructure", "Data Engineering &amp; Analytics",
            "Cybersecurity &amp; Identity", "IT Operations &amp; DevOps", "API Management &amp; Integrations"]
    def grid(prefix, items, fill):
        rows = ""
        for i in range(0, len(items), 4):
            cells = "".join(f'<TD BGCOLOR="{fill}" BORDER="1" COLOR="{MID}" WIDTH="190" HEIGHT="38"><FONT POINT-SIZE="10">{n0+1+i+j:02d} · {x}</FONT></TD>'
                            for j, x in enumerate(items[i:i + 4]) for n0 in [prefix])
            rows += f"<TR>{cells}</TR>"
        return rows
    lbl = (f'<<TABLE BORDER="0" CELLSPACING="6">'
           f'<TR><TD COLSPAN="4" BGCOLOR="{NAVY}"><FONT COLOR="white" POINT-SIZE="12"><B>Users: employees · managers · B2B clients · retail customers · partners</B></FONT></TD></TR>'
           f'<TR><TD COLSPAN="4" ALIGN="LEFT"><FONT COLOR="{NAVY}" POINT-SIZE="12"><B>Core Business Units (revenue-generating)</B></FONT></TD></TR>{grid(0, core, LIGHT)}'
           f'<TR><TD COLSPAN="4" ALIGN="LEFT"><FONT COLOR="{NAVY}" POINT-SIZE="12"><B>Corporate &amp; Supporting Departments</B></FONT></TD></TR>{grid(8, corp, PALE)}'
           f'<TR><TD COLSPAN="4" ALIGN="LEFT"><FONT COLOR="{NAVY}" POINT-SIZE="12"><B>Shared Technology Core (platform services consumed by all units)</B></FONT></TD></TR>{grid(14, tech, "white")}'
           f'<TR><TD COLSPAN="4" BGCOLOR="{MID}"><FONT COLOR="white" POINT-SIZE="11"><B>One shared AWS-first cloud platform · common identity · shared data platform with per-department ownership · central audit</B></FONT></TD></TR>'
           f'</TABLE>>')
    render("01_enterprise_business_architecture", f'digraph G {{ {HEAD} n [shape=plaintext style="" label={lbl}]; }}')


# ---------------------------------------------------------------- 02 Overall system architecture
def d02():
    dot = f'''digraph G {{ {HEAD} rankdir=TB; newrank=true; compound=true;
  label=<<B>Overall System Architecture — logical layers (target production design)</B>>;
  users [label="Employees · Managers¶B2B clients · Customers · Partners" fillcolor="{NAVY}" fontcolor="white" color="{NAVY}"];
  ext   [label="External systems¶payment PSP · logistics · e-mail · ad platforms · ERP" fillcolor="white" style="rounded,dashed"];
  {cluster("edge", "1 · Access &amp; Edge", 'spa [label="Web SPA (React)¶static on CDN"]; gw [label="API edge¶JWT validation · throttling · WAF"]; idp [label="Identity provider¶OIDC · MFA · SSO"];', fill="white")}
  {cluster("app", "2 · Business Domain Services (modular, one bounded context per department group)",
    'mods [label="Domain modules: Sales/CRM · E-Commerce · Product/R&amp;D · PMO · Consulting/DT · Marketing¶HR · Finance · Legal · Procurement · Support · Admin" shape=box3d fillcolor="'+LIGHT+'"];'
    'pol [label="Policy &amp; Approval service¶(RBAC/ABAC, human-in-the-loop)"]; notif [label="Notification service"]; integ [label="Integration adapters¶(idempotent, outbox)"];')}
  {cluster("ai", "3 · Multi-Agent AI Layer",
    'orch [label="Central Orchestrator¶+ Supervisor"]; agents [label="Specialist agent pool¶(20 logical roles)" shape=box3d]; guard [label="Security &amp; Policy¶Validation Agent"]; tools [label="Tool registry¶(scoped, typed tools)"]; rag [label="Knowledge / RAG¶(permission-filtered)"];')}
  {cluster("flow", "4 · Workflow &amp; Messaging", 'wf [label="Durable workflow engine¶(long-running, approvals)"]; q [label="Task queues + DLQ"]; bus [label="Domain event bus"];')}
  {cluster("data", "5 · Data Platform", 'rdb [label="Relational system of record¶(schema per domain, RLS)" shape=cylinder]; kv [label="Agent state / idempotency¶(key-value, TTL)" shape=cylinder]; obj [label="Documents &amp; reports¶(object storage)" shape=cylinder]; cache [label="Cache" shape=cylinder]; dwh [label="Analytics marts¶(read models)" shape=cylinder];')}
  {cluster("abs", "6 · Cloud Abstraction Interfaces", 'ifc [label="StorageProvider · QueueProvider · EventBus · WorkflowEngine · ModelProvider · SecretStore · IdentityProvider" fillcolor="white"];', fill=LIGHT)}
  {cluster("x", "Cross-cutting", 'obs [label="Observability¶(OpenTelemetry)"]; audit [label="Audit log¶(immutable)"]; sec [label="Secrets · Keys · IAM"];', fill="white", dashed=True)}
  aws [label="AWS reference implementation (eu-central-1)" fillcolor="{NAVY}" fontcolor="white"];
  fut [label="Future portability targets¶Azure · Google Cloud (not deployed)" style="rounded,dashed" fillcolor="white"];
  users -> spa [label="HTTPS"]; users -> idp [label="login"]; spa -> gw [label="REST /api"]; gw -> mods [label="authorized request" lhead=cluster_app];
  mods -> pol; mods -> wf [label="start process"]; wf -> q; q -> orch [label="task"]; orch -> agents; agents -> tools; agents -> rag; tools -> guard [label="pre-execution check"];
  guard -> pol [label="sensitive action → approval"]; pol -> notif; mods -> bus [label="domain events"]; bus -> wf;
  integ -> ext [label="TLS, signed"]; tools -> mods [label="read/propose via API"]; mods -> integ;
  mods -> rdb; orch -> kv; mods -> obj; gw -> cache [style=dashed]; rdb -> dwh [label="CDC / ETL"];
  rdb -> ifc [style=invis]; ifc -> aws; ifc -> fut [style=dashed];
  agents -> obs [style=dashed constraint=false]; pol -> audit [style=dashed constraint=false];
}}'''
    render("02_overall_system_architecture", dot)


# ---------------------------------------------------------------- 03 AWS infrastructure
def d03():
    dot = f'''digraph G {{ {HEAD} rankdir=LR; compound=true; nodesep=0.25; ranksep=0.55;
  node [shape=plaintext style="" margin=0];
  label=<<B>AWS Reference Infrastructure — Region eu-central-1 (Frankfurt), 2 Availability Zones</B>>;
  user [label="Users¶(browser / partner API)" shape=box style="rounded,filled" fillcolor="{NAVY}" fontcolor="white" margin="0.15,0.07"];
  {cluster("glob", "Global / edge", f'r53 [label={icon("Amazon-Route-53","Route 53","DNS")}]; cf [label={icon("Amazon-CloudFront","CloudFront","CDN + TLS")}]; waf [label={icon("AWS-WAF","AWS WAF","+ Shield Std")}];', fill="white")}
  {cluster("reg", "Regional managed services (outside VPC, reached via VPC endpoints)",
    f'cog [label={icon("Amazon-Cognito","Cognito","OIDC · MFA")}]; apigw [label={icon("Amazon-API-Gateway","API Gateway","HTTP API · JWT")}]; s3 [label={icon("Amazon-Simple-Storage-Service","S3","SPA · docs · audit")}];'
    f'sfn [label={icon("AWS-Step-Functions","Step Functions","workflows")}]; sqs [label={icon("Amazon-Simple-Queue-Service","SQS","queues + DLQ")}]; eb [label={icon("Amazon-EventBridge","EventBridge","event bus")}];'
    f'brk [label={icon("Amazon-Bedrock","Bedrock","LLM + Guardrails")}]; ddb [label={icon("Amazon-DynamoDB","DynamoDB","agent state")}]; lam [label={icon("AWS-Lambda","Lambda","event glue")}];'
    f'sns [label={icon("Amazon-Simple-Notification-Service","SNS","alerts")}]; ses [label={icon("Amazon-Simple-Email-Service","SES","e-mail")}];', fill="white")}
  {cluster("vpc", "VPC 10.20.0.0/16",
    cluster("pub", "Public subnets (AZ-a, AZ-b)", f'nat [label="NAT Gateway ×2¶(egress to partners only)" shape=box style="rounded,filled" fillcolor="white" margin="0.1,0.05"];', fill="#EEF5EC", color="#7A9A6E") +
    cluster("app", "Private app subnets (AZ-a, AZ-b)", f'vpcl [label="VPC Link" shape=box style="rounded,filled" fillcolor="white" margin="0.1,0.05"]; alb [label={icon("Elastic-Load-Balancing","Internal ALB","path routing")}]; ecs [label={icon("AWS-Fargate","ECS on Fargate","api · agent · integration")}]; vpce [label="Interface / gateway¶VPC endpoints" shape=box style="rounded,filled" fillcolor="white" margin="0.1,0.05"];', fill=LIGHT) +
    cluster("db", "Private data subnets (AZ-a, AZ-b)", f'rds [label={icon("Amazon-RDS","RDS PostgreSQL","Multi-AZ + pgvector")}]; ec [label={icon("Amazon-ElastiCache","ElastiCache","Valkey/Redis")}];', fill=PALE),
    fill="white", color=NAVY)}
  {cluster("ops", "Security · Operations · FinOps",
    f'kms [label={icon("AWS-Key-Management-Service","KMS","CMKs")}]; sm [label={icon("AWS-Secrets-Manager","Secrets Mgr","")}]; cw [label={icon("Amazon-CloudWatch","CloudWatch","+ X-Ray")}]; ct [label={icon("AWS-CloudTrail","CloudTrail","org trail")}];'
    f'gd [label={icon("Amazon-GuardDuty","GuardDuty","")}]; bk [label={icon("AWS-Backup","AWS Backup","→ eu-west-1")}]; ecr [label={icon("Amazon-Elastic-Container-Registry","ECR","images")}]; bud [label={icon("AWS-Budgets","Budgets","+ Cost Explorer")}];', fill="white", dashed=True)}
  user -> r53 [label="DNS"]; user -> cf [label="HTTPS"]; waf -> cf [label="filters" dir=none style=dashed];
  cf -> s3 [label="static (OAC)"]; cf -> apigw [label="/api/*"]; user -> cog [label="OIDC login"]; apigw -> cog [label="JWKS" style=dashed];
  apigw -> vpcl -> alb -> ecs [label="HTTP"];
  ecs -> rds [label="TLS 5432"]; ecs -> ec [label="TLS 6379"];
  ecs -> vpce; vpce -> brk; vpce -> sqs; vpce -> sfn; vpce -> ddb; vpce -> s3; vpce -> eb;
  sfn -> sqs [label="task + token"]; eb -> sfn [label="rules"]; s3 -> lam [label="object created"]; lam -> eb;
  ecs -> nat [label="partner APIs"]; sfn -> sns; ecs -> ses [style=dashed];
  ecs -> cw [style=dashed lhead=cluster_ops];
}}'''
    render("03_aws_infrastructure_architecture", dot)


# ---------------------------------------------------------------- 04 Multi-agent architecture
def d04():
    groups = {
        "Revenue &amp; Market": ["Sales &amp; Upselling", "CRM", "Marketing", "Branding", "E-Commerce", "Customer Support"],
        "Build &amp; Deliver": ["Software Engineering", "Product Management", "Research &amp; Development", "Digital Transformation", "Project Management", "Resource Planning"],
        "Corporate": ["HR", "Finance", "Legal &amp; Compliance", "Procurement"],
        "Insight &amp; Operations": ["Data Analytics", "Reporting", "IT Operations"],
    }
    body = ""
    for gi, (g, ags) in enumerate(groups.items()):
        nodes = " ".join(f'a{gi}_{i} [label="{a} Agent" fillcolor="white"];' for i, a in enumerate(ags))
        body += cluster(f"g{gi}", g, nodes, fill=PALE)
    dot = f'''digraph G {{ {HEAD} rankdir=TB; compound=true; ranksep=0.6;
  label=<<B>Multi-Agent AI Architecture — logical roles vs. physical deployment</B>>;
  req [label="Request / domain event¶(user, API, schedule)" fillcolor="{NAVY}" fontcolor="white"];
  orch [label="Central Orchestrator Agent¶intent → plan (DAG) · routing · budget" fillcolor="{LIGHT}" penwidth=2];
  sup [label="Supervisor Agent¶quality gate · retries · escalation · merge" fillcolor="{LIGHT}" penwidth=2];
  sec [label="Security &amp; Policy Validation Agent¶(deterministic policy engine + LLM checks)" fillcolor="#FFFFFF" color="{NAVY}" penwidth=2];
  {body}
  {cluster("shared", "Shared agent services", 'tools [label="Tool registry¶(typed JSON schemas, scopes)"]; mem [label="Memory¶short-term (DynamoDB, TTL) · long-term (pgvector)"]; rag [label="RAG retriever¶(ACL-filtered chunks + citations)"]; llm [label="ModelProvider¶(Bedrock / mock)"]; ledger [label="Execution ledger &amp; audit"];', fill="white")}
  hitl [label="Human approval¶(Approval Center)" shape=octagon fillcolor="white" color="{NAVY}"];
  sys [label="Domain services (system of record)¶only path to state change" shape=box3d fillcolor="{LIGHT}"];
  req -> orch; orch -> sup [label="plan"]; sup -> a0_0 [lhead=cluster_g0 label="sub-tasks (parallel / sequential)"]; sup -> a1_0 [lhead=cluster_g1]; sup -> a2_0 [lhead=cluster_g2]; sup -> a3_0 [lhead=cluster_g3];
  a1_5 -> tools [ltail=cluster_g1]; a0_5 -> rag [ltail=cluster_g0]; a2_3 -> mem [ltail=cluster_g2]; a3_2 -> llm [ltail=cluster_g3];
  tools -> sec [label="every write-capable call"]; sec -> hitl [label="sensitive → proposal"]; sec -> sys [label="allowed (low risk)"]; hitl -> sys [label="approved action"];
  sys -> ledger [style=dashed]; sec -> ledger [style=dashed];
  phys [shape=note fillcolor="white" color="{GRAY}" fontsize=10 label="Physical deployment: 22 logical roles run in 3 ECS services —¶agent-orchestrator (orchestrator, supervisor, security),¶agent-workers (role = config + prompt + tool scope, scaled on SQS depth),¶integration-workers (external I/O). A role is NOT a microservice."];
}}'''
    render("04_multi_agent_architecture", dot)


# ---------------------------------------------------------------- 05 Cloud-agnostic abstraction
def d05():
    rows = [("StorageProvider", "S3", "Azure Blob", "Cloud Storage", "Local FS / MinIO"),
            ("QueueProvider", "SQS", "Service Bus", "Pub/Sub", "In-memory / SQLite"),
            ("EventBus", "EventBridge", "Event Grid", "Eventarc", "In-process bus"),
            ("WorkflowEngine", "Step Functions", "Durable Functions / Logic Apps", "Workflows", "Python state machine"),
            ("ModelProvider", "Bedrock", "Azure OpenAI / AI Foundry", "Vertex AI", "Deterministic mock"),
            ("SecretStore", "Secrets Manager + KMS", "Key Vault", "Secret Manager", ".env (dev only)"),
            ("IdentityProvider (OIDC)", "Cognito", "Entra ID", "Identity Platform", "Static dev tokens"),
            ("Relational DB", "RDS PostgreSQL", "Azure DB for PostgreSQL", "Cloud SQL PostgreSQL", "SQLite / PostgreSQL"),
            ("Container runtime (OCI)", "ECS Fargate", "Container Apps / AKS", "Cloud Run / GKE", "Docker / uvicorn")]
    hdr = "".join(f'<TD BGCOLOR="{NAVY}"><FONT COLOR="white"><B>{h}</B></FONT></TD>' for h in
                  ["Port (interface owned by app)", "AWS adapter (implemented target)", "Azure (future option)", "Google Cloud (future option)", "Local MVP adapter (implemented)"])
    body = "".join("<TR>" + "".join(f'<TD BGCOLOR="{c}" ALIGN="LEFT">{v}</TD>' for v, c in zip(r, [LIGHT, "white", PALE, PALE, "white"])) + "</TR>" for r in rows)
    lbl = f'<<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="6" COLOR="{MID}">{"<TR>"+hdr+"</TR>"}{body}</TABLE>>'
    dot = f'''digraph G {{ {HEAD} rankdir=TB; label=<<B>Cloud-Agnostic Abstraction (Ports &amp; Adapters) — reduces, does not eliminate, provider lock-in</B>>;
  core [label="Domain core + Multi-Agent runtime¶(pure Python/TypeScript, no cloud SDK imports)" fillcolor="{NAVY}" fontcolor="white" fontsize=12];
  t [shape=plaintext style="" label={lbl}];
  note [shape=note fillcolor="white" color="{GRAY}" label="Still provider-specific after abstraction: IAM policies, VPC/network design,¶workflow semantics (task tokens, retries), managed-service limits, data egress cost,¶model behaviour differences. Portability = re-implement adapters + IaC, not lift-and-shift."];
  core -> t [label="depends only on ports"]; t -> note [style=dashed arrowhead=none];
}}'''
    render("05_cloud_agnostic_abstraction", dot)


# ---------------------------------------------------------------- 06 Network & security
def d06():
    dot = f'''digraph G {{ {HEAD} rankdir=LR; compound=true;
  label=<<B>Network &amp; Security Architecture — Zero Trust, defense in depth</B>>;
  inet [label="Internet¶(untrusted)" fillcolor="white" style="rounded,dashed"];
  {cluster("l1", "L1 · Edge", 'cf [label="CloudFront¶TLS 1.2+ · HSTS"]; waf [label="WAF: managed rules,¶rate limit, geo, bot"]; sh [label="Shield Standard¶(DDoS L3/L4)"];', fill="white")}
  {cluster("l2", "L2 · Identity &amp; API", 'cog [label="Cognito / corporate IdP¶MFA (TOTP/WebAuthn)"]; gw [label="API Gateway¶JWT authorizer · scopes¶per-client throttling"];', fill="white")}
  {cluster("vpc", "L3 · VPC (no public IPs on workloads)",
    cluster("pub", "Public subnet", 'nat [label="NAT GW¶egress allow-list"];', fill="#EEF5EC", color="#7A9A6E") +
    cluster("app", "Private app subnet · SG-app", 'alb [label="internal ALB¶SG: from VPC Link only"]; api [label="api service¶task role: domain-scoped"]; agt [label="agent workers¶task role: no DB write"]; int [label="integration workers¶only NAT egress"];', fill=LIGHT) +
    cluster("data", "Private data subnet · SG-data", 'rds [label="RDS PostgreSQL¶SG: 5432 from SG-app¶RLS per department"]; red [label="ElastiCache¶TLS + AUTH"];', fill=PALE) +
    'vpce [label="VPC endpoints¶(endpoint policies)"];', fill="white", color=NAVY)}
  {cluster("l4", "L4 · Data protection &amp; detection", 'kms [label="KMS CMKs per data domain¶(HR, Finance, Docs, Audit)"]; sm [label="Secrets Manager¶(rotation)"]; ct [label="CloudTrail → S3 Object Lock"]; gd [label="GuardDuty · Security Hub¶· IAM Access Analyzer"];', fill="white", dashed=True)}
  {cluster("l5", "L5 · AI guardrails", 'pi [label="Input: prompt-injection¶filter + content isolation"]; pe [label="Policy engine:¶tool allow-list, risk tier"]; dl [label="Output: PII redaction,¶schema validation, citations"];', fill="white", dashed=True)}
  inet -> cf; sh -> cf [dir=none style=dashed]; waf -> cf [dir=none style=dashed]; cf -> gw [label="/api/*"]; inet -> cog [label="auth"]; gw -> alb [label="VPC Link"];
  alb -> api; alb -> agt [style=invis]; api -> rds; agt -> api [label="tool calls via API¶(service JWT, mTLS-ready)"]; api -> red; int -> nat; nat -> inet [label="allow-listed¶partners"];
  agt -> vpce [label="Bedrock, SQS, S3"]; agt -> pi [style=dashed lhead=cluster_l5]; rds -> kms [style=dashed lhead=cluster_l4];
}}'''
    render("06_network_security_architecture", dot)


# ---------------------------------------------------------------- 07 Data flow diagram
def d07():
    dot = f'''digraph G {{ {HEAD} rankdir=LR;
  label=<<B>Data Flow Diagram (Level 1) — classification-aware flows</B>>;
  node [shape=box];
  u [label="Employee /¶Manager" fillcolor="{NAVY}" fontcolor="white"]; c [label="B2B / retail¶customer" fillcolor="{NAVY}" fontcolor="white"]; p [label="External partner¶(PSP, carrier)" fillcolor="white" style="rounded,dashed"];
  p1 [label="P1 Authenticate &amp;¶authorize" shape=ellipse]; p2 [label="P2 Domain transaction¶(order, project, invoice)" shape=ellipse]; p3 [label="P3 Agent task¶execution" shape=ellipse];
  p4 [label="P4 Approval¶decision" shape=ellipse]; p5 [label="P5 Analytics &amp;¶reporting" shape=ellipse]; p6 [label="P6 Integration¶(outbox relay)" shape=ellipse];
  d1 [label="D1 Business records¶(PostgreSQL, schema per domain)" shape=cylinder]; d2 [label="D2 Documents¶(S3, SSE-KMS)" shape=cylinder]; d3 [label="D3 Agent state &amp; memory¶(DynamoDB TTL / pgvector)" shape=cylinder];
  d4 [label="D4 Audit log¶(append-only, Object Lock)" shape=cylinder]; d5 [label="D5 Analytics marts¶(pseudonymised)" shape=cylinder];
  u -> p1 [label="credentials + MFA"]; c -> p1; p1 -> p2 [label="JWT: role, dept, tenant"];
  p2 -> d1 [label="CRUD (RLS)"]; p2 -> d2 [label="files"]; p2 -> p3 [label="task request"];
  p3 -> d3 [label="context, scratchpad"]; p3 -> d1 [label="read-only view"]; p3 -> p4 [label="proposal (no side effect)"];
  p4 -> p2 [label="approved command"]; u -> p4 [label="approve / reject"]; p2 -> p6 [label="outbox event"]; p6 -> p <- p6 [label="signed API call"];
  d1 -> p5 [label="CDC, PII masked"]; p5 -> d5; d5 -> u [label="KPI dashboards"];
  p1 -> d4 [style=dashed]; p2 -> d4 [style=dashed]; p3 -> d4 [style=dashed]; p4 -> d4 [style=dashed label="who · what · when · why"];
}}'''
    dot = dot.replace("p6 -> p <- p6", "p6 -> p")
    render("07_data_flow_diagram", dot)


# ---------------------------------------------------------------- 08 ER diagram
def d08():
    ents = {
        "business_unit": ["id PK", "code", "name", "category"],
        "department": ["id PK", "business_unit_id FK", "name", "cost_center"],
        "user": ["id PK", "department_id FK", "email", "status", "mfa_enabled"],
        "role": ["id PK", "name", "scope"],
        "user_role": ["user_id FK", "role_id FK", "department_id FK"],
        "customer": ["id PK", "type (B2B/B2C)", "owner_dept_id FK", "pii_class"],
        "product": ["id PK", "owner_dept_id FK", "sku", "type", "price"],
        "inventory": ["product_id FK", "warehouse", "on_hand", "reserved"],
        "order": ["id PK", "customer_id FK", "status", "total", "idempotency_key"],
        "order_line": ["order_id FK", "product_id FK", "qty", "unit_price"],
        "invoice": ["id PK", "order_id / project_id FK", "amount", "status"],
        "project": ["id PK", "customer_id FK", "owner_dept_id FK", "budget", "status"],
        "team": ["id PK", "project_id FK", "lead_user_id FK"],
        "task": ["id PK", "project_id FK", "assignee_id FK", "status", "due"],
        "document": ["id PK", "owner_dept_id FK", "s3_key", "classification"],
        "agent": ["id PK", "role", "tool_scopes", "model", "version"],
        "workflow_run": ["id PK", "type", "status", "correlation_id", "started_by FK"],
        "agent_execution": ["id PK", "workflow_run_id FK", "agent_id FK", "status", "tokens", "cost"],
        "approval_request": ["id PK", "agent_execution_id FK", "action", "risk", "approver_id FK", "decision"],
        "notification": ["id PK", "user_id FK", "channel", "status"],
        "audit_log": ["id PK", "actor", "action", "resource", "ts", "hash_prev"],
    }
    nodes = ""
    for e, cols in ents.items():
        rows = "".join(f'<TR><TD ALIGN="LEFT"><FONT POINT-SIZE="9">{c}</FONT></TD></TR>' for c in cols)
        nodes += f'{e} [shape=plaintext style="" label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" COLOR="{MID}"><TR><TD BGCOLOR="{NAVY}"><FONT COLOR="white"><B>{e}</B></FONT></TD></TR>{rows}</TABLE>>];\n'
    rel = [("business_unit", "department", "1:N"), ("department", "user", "1:N"), ("user", "user_role", "1:N"), ("role", "user_role", "1:N"),
           ("customer", "order", "1:N"), ("order", "order_line", "1:N"), ("product", "order_line", "1:N"), ("product", "inventory", "1:N"),
           ("order", "invoice", "1:0..1"), ("customer", "project", "1:N"), ("project", "team", "1:N"), ("project", "task", "1:N"), ("project", "invoice", "1:N"),
           ("user", "task", "1:N"), ("department", "document", "1:N"), ("department", "product", "1:N"), ("workflow_run", "agent_execution", "1:N"), ("agent", "agent_execution", "1:N"),
           ("agent_execution", "approval_request", "1:0..N"), ("user", "approval_request", "approver"), ("user", "notification", "1:N"), ("user", "workflow_run", "starts")]
    edges = "".join(f'{a} -> {b} [label="{l}" arrowhead=crow];\n' for a, b, l in rel)
    dot = f'digraph G {{ {HEAD} rankdir=LR; ranksep=0.7; nodesep=0.2; label=<<B>Entity Relationship Diagram — core enterprise &amp; agent entities (audit_log written by all, no FK)</B>>; {nodes} {edges} }}'
    render("08_entity_relationship_diagram", dot)


# ---------------------------------------------------------------- 09 Sequence diagram (matplotlib)
def seq(name, title, actors, msgs, notes=(), height=None):
    n = len(actors); H = height or (1.4 + 0.42 * len(msgs))
    fig, ax = plt.subplots(figsize=(13, H)); ax.set_xlim(0, n); ax.set_ylim(-len(msgs) - 1.2, 1.2); ax.axis("off")
    ax.set_title(title, fontsize=13, color=NAVY, loc="left", fontweight="bold", family="DejaVu Sans")
    xs = [i + 0.5 for i in range(n)]
    for x, a in zip(xs, actors):
        ax.add_patch(FancyBboxPatch((x - 0.42, 0.25), 0.84, 0.7, boxstyle="round,pad=0.02", fc=NAVY if a.startswith("*") else LIGHT, ec=MID))
        ax.text(x, 0.6, a.strip("*"), ha="center", va="center", fontsize=8.5, color="white" if a.startswith("*") else "#111827", family="DejaVu Sans", wrap=True)
        ax.plot([x, x], [0.25, -len(msgs) - 0.8], color=LGRAY, lw=1.2, zorder=0)
    for i, (s, t, txt, *k) in enumerate(msgs):
        y = -i - 0.5; dashed = bool(k and "r" in k[0])
        if s == t:
            ax.annotate("", xy=(xs[s] + 0.02, y - 0.22), xytext=(xs[s] + 0.02, y), arrowprops=dict(arrowstyle="->", color=MID, connectionstyle="arc3,rad=-1.2"))
            ax.text(xs[s] + 0.12, y - 0.05, txt, fontsize=7.8, color="#111827", family="DejaVu Sans")
            continue
        ax.annotate("", xy=(xs[t], y), xytext=(xs[s], y), arrowprops=dict(arrowstyle="-|>", color=GRAY if dashed else MID, lw=1.1, ls="--" if dashed else "-"))
        ax.text((xs[s] + xs[t]) / 2, y + 0.07, txt, ha="center", fontsize=7.8, color="#111827", family="DejaVu Sans",
                bbox=dict(fc="white", ec="none", pad=0.5))
    for (i0, i1, txt) in notes:
        ax.add_patch(FancyBboxPatch((0.03, -i1 - 0.95), n - 0.06, (i1 - i0) + 0.9, boxstyle="round,pad=0.01", fc="none", ec=MID, ls=":", lw=1))
        ax.text(0.08, -i0 - 0.12, txt, fontsize=7.5, color=MID, family="DejaVu Sans", style="italic")
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=200, bbox_inches="tight"); fig.savefig(os.path.join(OUT, name + ".svg"), bbox_inches="tight"); plt.close(fig)
    print("ok", name)


def d09():
    A = ["*Sales manager", "API / Domain svc", "Step Functions", "SQS", "Orchestrator", "Specialist agents", "Policy Agent", "Bedrock", "Approval Center"]
    M = [(0, 1, "POST /b2b-requests (JWT)"), (1, 1, "validate, write row + outbox (1 tx)"), (1, 0, "202 Accepted + workflow_id", "r"),
         (1, 2, "StartExecution(idempotency key)"), (2, 3, "SendMessage(task, taskToken)"), (3, 4, "poll / receive"),
         (4, 7, "plan request (JSON schema)"), (7, 4, "plan DAG", "r"), (4, 5, "fan-out: Sales, PMO, Resource, Finance (parallel)"),
         (5, 1, "read-only tool calls (scoped)"), (5, 7, "reason / draft"), (5, 4, "structured results + evidence ids", "r"),
         (4, 6, "validate: schema, policy, PII, price rules"), (6, 4, "risk = HIGH → needs approval", "r"),
         (4, 2, "SendTaskSuccess(proposal)"), (2, 8, "create approval request"), (8, 0, "notify: proposal ready"),
         (0, 8, "approve (MFA step-up)"), (8, 2, "SendTaskSuccess(decision)"), (2, 1, "execute: create quote, PDF to S3"), (1, 0, "quote issued · audit event", "r")]
    seq("09_agent_communication_sequence", "Agent Communication Sequence — Scenario A (B2B request → approved quote)", A, M,
        notes=[(8, 11, "parallel branch; each call has timeout, 3 retries w/ jittered backoff, failures → DLQ"), (15, 18, "workflow paused (waitForTaskToken, max 72 h) — no side effect before approval")])


# ---------------------------------------------------------------- 10 E2E business workflows
def d10():
    dot = f'''digraph G {{ {HEAD} rankdir=LR; nodesep=0.25; ranksep=0.35; label=<<B>End-to-End Business Workflows A–E (✓ = human approval gate)</B>>;
  node [fontsize=10];
  {cluster("A", "A · New B2B customer", 'a1 [label="Request¶intake"]; a2 [label="Needs analysis¶(Consulting/DT)"]; a3 [label="Team plan¶(Resource, HR)"]; a4 [label="Project plan¶(PMO)"]; a5 [label="Cost &amp; price¶(Finance, rules)"]; a6 [label="✓ Manager¶approval" shape=octagon]; a7 [label="Quote sent¶(CRM)"]; a1->a2->a3->a4->a5->a6->a7;')}
  {cluster("B", "B · Product development", 'b1 [label="Idea"]; b2 [label="R&amp;D¶feasibility"]; b3 [label="Build¶(Software)"]; b4 [label="Cost model¶(Finance)"]; b5 [label="Brand &amp;¶campaign"]; b6 [label="✓ Launch¶gate" shape=octagon]; b7 [label="Listed¶(E-Com/Sales)"]; b1->b2->b3->b4->b5->b6->b7;')}
  {cluster("C", "C · E-commerce order", 'c1 [label="Order¶(idempotent)"]; c2 [label="Stock¶reserve"]; c3 [label="Payment status¶(PSP webhook)"]; c4 [label="Logistics¶label"]; c5 [label="Support¶updates"]; c6 [label="✓ Refund &gt;¶threshold" shape=octagon]; c7 [label="Finance¶ledger/report"]; c1->c2->c3->c4->c5->c7; c5->c6->c7;')}
  {cluster("D", "D · Digital transformation", 'd1 [label="Client process¶docs"]; d2 [label="Process¶mining/analysis"]; d3 [label="Automation¶opportunities"]; d4 [label="Solution¶architecture"]; d5 [label="Delivery plan¶(PMO)"]; d6 [label="✓ Engagement¶approval" shape=octagon]; d7 [label="SOW¶(Legal)"]; d1->d2->d3->d4->d5->d6->d7;')}
  {cluster("E", "E · Executive decision support", 'e1 [label="Schedule /¶CEO query"]; e2 [label="Collect KPIs¶(read models)"]; e3 [label="Analyse¶trends"]; e4 [label="Risk¶identification"]; e5 [label="Report draft¶(cited)"]; e6 [label="✓ Analyst¶review" shape=octagon]; e7 [label="Board¶report PDF"]; e1->e2->e3->e4->e5->e6->e7;')}
  a1->b1->c1->d1->e1 [style=invis];
}}'''
    render("10_end_to_end_business_workflows", dot)


# ---------------------------------------------------------------- 11 Scalability
def d11():
    dot = f'''digraph G {{ {HEAD} rankdir=LR; label=<<B>Scalability &amp; Load Balancing — request path vs. queue path</B>>;
  u [label="Traffic" fillcolor="{NAVY}" fontcolor="white"];
  cf [label="CloudFront cache¶(static: ~90% hit target)"]; gw [label="API Gateway¶throttle: 50 rps/client, burst 100¶→ 429 backpressure"];
  alb [label="ALB¶least-outstanding-requests¶health check /healthz"];
  {cluster("api", "ECS service: api (stateless)", 'a1 [label="task"]; a2 [label="task"]; a3 [label="… 2–12 tasks" style="rounded,dashed"];', fill=LIGHT)}
  asg1 [label="Target tracking¶CPU 60% · ALB req/target 300" shape=note fillcolor="white"];
  q [label="SQS per priority¶P1 (interactive) · P2 (batch)¶visibility timeout 6× task"];
  {cluster("wk", "ECS service: agent-workers", 'w1 [label="worker"]; w2 [label="worker"]; w3 [label="… 1–20 tasks" style="rounded,dashed"];', fill=LIGHT)}
  asg2 [label="Step scaling on¶backlog per task &gt; 10¶or oldest msg age &gt; 60 s" shape=note fillcolor="white"];
  cb [label="Circuit breaker + token budget¶→ Bedrock (quota-aware,¶fallback to smaller model)"];
  db [label="RDS: writer + read replica¶RDS Proxy (pooling)" shape=cylinder]; ca [label="ElastiCache¶hot reads, rate limits, semantic cache" shape=cylinder];
  dlq [label="DLQ (maxReceive 3)¶→ ops alert" fillcolor="white"];
  u -> cf -> gw -> alb; alb -> a1; alb -> a2; alb -> a3; asg1 -> a3 [style=dashed arrowhead=none];
  a1 -> q [label="async job"]; q -> w1; q -> w2; q -> w3; asg2 -> w3 [style=dashed arrowhead=none]; q -> dlq [style=dashed];
  w1 -> cb; a2 -> db; a2 -> ca; w2 -> db [label="read replica"];
}}'''
    render("11_scalability_load_balancing", dot)


# ---------------------------------------------------------------- 12 HA / DR
def d12():
    dot = f'''digraph G {{ {HEAD} rankdir=LR; compound=true; label=<<B>High Availability (Multi-AZ) &amp; Disaster Recovery (backup-and-restore to eu-west-1)</B>>;
  {cluster("p", "Primary: eu-central-1",
    cluster("aza", "AZ-a", 'ea [label="ECS tasks"]; ra [label="RDS primary" shape=cylinder]; na [label="NAT GW"];', fill=LIGHT) +
    cluster("azb", "AZ-b", 'eb [label="ECS tasks"]; rb [label="RDS standby¶(sync replication)" shape=cylinder]; nb [label="NAT GW"];', fill=LIGHT) +
    'alb [label="ALB (both AZs)"]; reg [label="Regional services: S3 · SQS · DynamoDB ·¶Step Functions · Bedrock (multi-AZ by design)"]; bk [label="AWS Backup vault¶(daily, 35 d) + PITR"];', fill="white", color=NAVY)}
  {cluster("d", "DR: eu-west-1 (Ireland) — cold standby, no running compute",
    'vault [label="Backup vault copy¶(cross-region, cross-account)"]; s3r [label="S3 replica¶(CRR, Object Lock)"]; ddbr [label="DynamoDB PITR export¶/ global table (optional)"]; iac [label="IaC (Terraform/OpenTofu)¶+ ECR replication"];', fill=PALE, dashed=True)}
  r53 [label="Route 53¶health checks¶failover record"];
  alb -> ea; alb -> eb; ra -> rb [label="sync" dir=both]; ra -> bk [style=dashed]; bk -> vault [label="copy ≤ 1 h (RPO)"]; reg -> s3r [label="CRR"]; reg -> ddbr [style=dashed];
  r53 -> alb [label="primary"]; r53 -> iac [label="failover (manual decision)" style=dashed];
  t [shape=plaintext style="" label=<<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4" COLOR="{MID}">
  <TR><TD BGCOLOR="{NAVY}"><FONT COLOR="white"><B>Event</B></FONT></TD><TD BGCOLOR="{NAVY}"><FONT COLOR="white"><B>RTO target</B></FONT></TD><TD BGCOLOR="{NAVY}"><FONT COLOR="white"><B>RPO target</B></FONT></TD></TR>
  <TR><TD>Task / container failure</TD><TD>&lt; 2 min</TD><TD>0</TD></TR><TR><TD>AZ loss</TD><TD>&lt; 5 min</TD><TD>≈ 0 (sync standby)</TD></TR>
  <TR><TD>DB corruption / bad deploy</TD><TD>&lt; 2 h (PITR)</TD><TD>≤ 5 min</TD></TR><TR><TD>Region loss</TD><TD>≤ 8 h</TD><TD>≤ 1 h</TD></TR></TABLE>>];
}}'''
    render("12_high_availability_disaster_recovery", dot)


# ---------------------------------------------------------------- 13 Deployment
def d13():
    dot = f'''digraph G {{ {HEAD} rankdir=LR; label=<<B>Deployment Architecture — CI/CD, environments, IaC</B>>;
  dev [label="Developer¶(trunk-based, PR)" fillcolor="{NAVY}" fontcolor="white"]; git [label="Git repository¶(app + IaC)"];
  {cluster("ci", "CI pipeline (GitHub Actions, OIDC → AWS, no static keys)", 'ut [label="lint · unit ·¶contract tests"]; sast [label="SAST · SCA ·¶secret scan"]; img [label="build OCI image¶+ SBOM, sign"]; ev [label="agent eval suite¶(golden prompts, injection set)"]; ut->sast->img->ev;', fill=LIGHT)}
  ecr [label="ECR¶(scan on push, immutable tags)"];
  {cluster("acc", "AWS Organization — separate accounts", 'dv [label="dev account"]; st [label="staging account¶(prod-like, synthetic data)"]; pr [label="prod account¶(eu-central-1)"]; sa [label="security/log account¶(CloudTrail, GuardDuty admin)"]; bk [label="backup account¶(eu-west-1 vault)"];', fill=PALE)}
  tf [label="Terraform / OpenTofu¶plan → review → apply"]; cd [label="ECS rolling / blue-green¶(CodeDeploy), auto-rollback¶on alarm"]; app [label="✓ change approval¶(prod)" shape=octagon fillcolor="white"];
  dev -> git -> ut; ev -> ecr; ecr -> dv -> st -> app -> pr [label="promote same image"]; git -> tf [label="infra changes"]; tf -> dv; tf -> st; tf -> pr; cd -> pr [style=dashed]; pr -> sa [label="logs" style=dashed]; pr -> bk [label="backups" style=dashed];
}}'''
    render("13_deployment_architecture", dot)


# ---------------------------------------------------------------- 14 MVP
def d14():
    dot = f'''digraph G {{ {HEAD} rankdir=LR; label=<<B>Local MVP Architecture (implemented; runs offline, no AWS account)</B>>;
  b [label="Browser¶localhost:8000" fillcolor="{NAVY}" fontcolor="white"];
  {cluster("app", "Single Python process (FastAPI + uvicorn)",
    'ui [label="Static SPA (HTML/JS)¶13 views, 20 departments"]; api [label="REST API¶/api/*"]; rbac [label="Role header → RBAC¶(demo, not real auth)"]; wf [label="Workflow engine¶(state machine, approvals)"]; orch [label="Orchestrator + Supervisor¶+ 20 deterministic mock agents"]; pol [label="Policy Validation Agent¶(risk tiers, injection patterns)"];'
    'ui -> api -> rbac -> wf -> orch -> pol -> wf;', fill=LIGHT)}
  {cluster("ad", "Mock cloud adapters (same ports as AWS design)", 'st [label="LocalStorage¶(≈ S3)"]; q [label="InMemoryQueue¶(≈ SQS + DLQ)"]; m [label="MockModelProvider¶(≈ Bedrock)"]; e [label="LocalEventBus¶(≈ EventBridge)"];', fill=PALE)}
  db [label="SQLite¶synthetic enterprise data" shape=cylinder];
  b -> ui; orch -> m; wf -> q; wf -> e; api -> st; api -> db; wf -> db [label="audit, approvals"];
}}'''
    render("14_mvp_architecture", dot)


if __name__ == "__main__":
    for f in [d01, d02, d03, d04, d05, d06, d07, d08, d09, d10, d11, d12, d13, d14]:
        f()
