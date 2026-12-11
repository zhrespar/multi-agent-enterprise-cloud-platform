"""Estimated monthly AWS cost model for three scenarios (NOT a quote; no resources were provisioned).

Price basis (checked 2026-12-11):
  R = figure read on the official AWS pricing page; pages showed generic or US East example rates,
      NOT eu-central-1 tables.
  A = assumption: page table did not render for automated reading; value is a previously published
      list price used as a planning assumption. Must be confirmed in the AWS Pricing Calculator.
A regional factor (REGION_FACTOR) approximates the typical Frankfurt premium over US East.
Outputs: ../deliverables/03_Cost_Analysis/Cost_Analysis.xlsx (live formulas) and build/cost_results.json
"""
import json, os
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "..", "deliverables", "03_Cost_Analysis"); os.makedirs(OUTDIR, exist_ok=True)
REGION_FACTOR = 1.10
H = 730  # hours per month

SCEN = {"S": "Small-scale (200 employees, 10k AI workflows/mo)",
        "M": "Medium-scale (1,000 employees, 50k AI workflows/mo)",
        "L": "High-growth (5,000 employees, 250k AI workflows/mo)"}
DRIVERS = {  # documented usage assumptions
    "employees": (200, 1000, 5000), "peak_concurrent_users": (50, 250, 1200), "api_requests_M_per_month": (3, 15, 75),
    "ai_workflows_per_month": (10000, 50000, 250000), "assistant_queries_per_month": (20000, 100000, 500000),
    "relational_data_GB": (100, 500, 2000), "object_storage_GB": (200, 1000, 5000), "avg_vCPU_running": (5.5, 13, 43),
}

# (category, item, unit, (price S, M, L), basis, (qty S, M, L), formula note)
ITEMS = [
    ("Compute", "ECS Fargate (ARM) vCPU", "vCPU-hour", (0.0324,) * 3, "R", (5.5 * H, 13 * H, 43 * H), "avg running vCPU × 730 h"),
    ("Compute", "ECS Fargate (ARM) memory", "GB-hour", (0.00356,) * 3, "R", (11 * H, 26 * H, 86 * H), "avg GB (2 GB per vCPU) × 730 h"),
    ("Database", "RDS PostgreSQL Multi-AZ instance", "instance-hour", (0.130, 0.336, 0.672), "A", (H, H, H), "t4g.medium / m7g.large / m7g.xlarge, Multi-AZ"),
    ("Database", "RDS read replica (L only)", "instance-hour", (0, 0, 0.336), "A", (0, 0, H), "m7g.large replica"),
    ("Database", "RDS gp3 storage (Multi-AZ = 2 copies)", "GB-month", (0.23,) * 3, "A", (100, 500, 2000), "data GB"),
    ("Database", "RDS Proxy", "DB vCPU-hour", (0.015,) * 3, "A", (0, 2 * H, 4 * H), "DB vCPU × 730 h (M, L)"),
    ("Database", "ElastiCache (2 nodes, primary + replica)", "node-hour", (0.032, 0.065, 0.158), "A", (2 * H, 2 * H, 2 * H), "t4g.small / t4g.medium / m7g.large"),
    ("Database", "DynamoDB on-demand writes", "million WRU", (0.625,) * 3, "A", (0.4, 2, 10), "workflows × 40 writes"),
    ("Database", "DynamoDB on-demand reads", "million RRU", (0.125,) * 3, "A", (1.2, 6, 30), "3 × writes"),
    ("Storage", "S3 Standard storage", "GB-month", (0.023,) * 3, "A", (200, 1000, 5000), "documents, reports, audit archive"),
    ("Storage", "S3 PUT/COPY/POST requests", "1,000 requests", (0.005,) * 3, "A", (500, 2500, 12500), ""),
    ("Storage", "ECR image storage", "GB-month", (0.10,) * 3, "A", (10, 20, 40), ""),
    ("Network", "Application Load Balancer", "ALB-hour", (0.0225,) * 3, "R", (H, H, H), "1 internal ALB"),
    ("Network", "ALB capacity units", "LCU-hour", (0.008,) * 3, "R", (2 * H, 6 * H, 20 * H), "avg LCU × 730"),
    ("Network", "NAT Gateway (2 AZ)", "NAT-hour", (0.045,) * 3, "R", (2 * H, 2 * H, 2 * H), "2 gateways × 730 h"),
    ("Network", "NAT data processed", "GB", (0.045,) * 3, "R", (50, 250, 1000), "partner API egress only"),
    ("Network", "Interface VPC endpoints (8 × 2 AZ)", "endpoint-AZ-hour", (0.01,) * 3, "R", (16 * H, 16 * H, 16 * H), "8 endpoints × 2 AZ × 730 h"),
    ("Network", "VPC endpoint data processed", "GB", (0.01,) * 3, "R", (100, 500, 2500), ""),
    ("Network", "CloudFront data out (Europe, after 1 TB free)", "GB", (0.085,) * 3, "R", (0, 1000, 9000), "total out minus 1,000 GB free"),
    ("Network", "CloudFront HTTPS requests", "10,000 requests", (0.009,) * 3, "A", (300, 1500, 7500), ""),
    ("Network", "Inter-AZ data transfer", "GB", (0.02,) * 3, "A", (200, 1000, 5000), "$0.01/GB each direction"),
    ("Network", "Route 53 (zone, queries, health checks)", "USD lump", (1,) * 3, "A", (3, 5, 10), ""),
    ("API & messaging", "API Gateway HTTP API", "million requests", (1.00,) * 3, "R", (3, 15, 75), ""),
    ("API & messaging", "SQS standard (after 1M free)", "million requests", (0.40,) * 3, "A", (4, 24, 124), "≈ 5 req per agent task"),
    ("API & messaging", "Step Functions Standard (after 4k free)", "1,000 transitions", (0.025,) * 3, "R", (296, 1496, 7496), "workflows × 30 transitions"),
    ("API & messaging", "EventBridge custom events", "million events", (1.00,) * 3, "A", (0.2, 1, 5), ""),
    ("API & messaging", "SES e-mail", "1,000 e-mails", (0.10,) * 3, "A", (20, 100, 500), ""),
    ("AI inference", "Bedrock small model — input tokens", "million tokens", (1.00,) * 3, "A", (184, 920, 4600), "80% of workflow calls + assistant queries"),
    ("AI inference", "Bedrock small model — output tokens", "million tokens", (5.00,) * 3, "A", (36.8, 184, 920), ""),
    ("AI inference", "Bedrock large model — input tokens", "million tokens", (3.00,) * 3, "A", (36, 180, 900), "20% of workflow calls"),
    ("AI inference", "Bedrock large model — output tokens", "million tokens", (15.00,) * 3, "A", (7.2, 36, 180), ""),
    ("AI inference", "Embeddings (RAG ingestion)", "million tokens", (0.02,) * 3, "A", (50, 250, 1250), ""),
    ("Observability", "CloudWatch Logs ingestion", "GB", (0.50,) * 3, "R", (30, 150, 750), ""),
    ("Observability", "CloudWatch Logs storage (90 days)", "GB-month", (0.03,) * 3, "R", (90, 450, 2250), ""),
    ("Observability", "Custom metrics", "metric-month", (0.30,) * 3, "A", (100, 250, 600), ""),
    ("Observability", "Alarms", "alarm-month", (0.10,) * 3, "A", (50, 100, 200), ""),
    ("Observability", "X-Ray traces (sampled)", "million traces", (5.00,) * 3, "A", (1, 3, 10), ""),
    ("Security", "WAF web ACL", "ACL-month", (5.00,) * 3, "R", (1, 1, 1), "pricing valid to 31 Jan 2027"),
    ("Security", "WAF rules", "rule-month", (1.00,) * 3, "R", (10, 10, 12), ""),
    ("Security", "WAF requests", "million requests", (0.60,) * 3, "R", (3, 15, 75), ""),
    ("Security", "Cognito federated (SAML/OIDC) MAU above 50 free", "MAU", (0.015,) * 3, "R", (150, 950, 4950), "employees − 50"),
    ("Security", "Secrets Manager", "secret-month", (0.40,) * 3, "R", (20, 30, 50), ""),
    ("Security", "KMS customer-managed keys", "key-month", (1.00,) * 3, "R", (6, 6, 8), ""),
    ("Security", "KMS requests (after 20k free)", "10,000 requests", (0.03,) * 3, "R", (100, 500, 2500), ""),
    ("Security", "GuardDuty (usage-based estimate)", "USD lump", (1,) * 3, "A", (40, 120, 450), "estimate"),
    ("Security", "Security Hub + Config (estimate)", "USD lump", (1,) * 3, "A", (25, 65, 180), "estimate"),
    ("Security", "CloudTrail data events", "100,000 events", (0.10,) * 3, "A", (10, 50, 250), "management events: 1st trail free"),
    ("Backup & DR", "AWS Backup snapshot storage (primary)", "GB-month", (0.095,) * 3, "A", (200, 1000, 4000), ""),
    ("Backup & DR", "Backup copy storage (eu-west-1)", "GB-month", (0.095,) * 3, "A", (200, 1000, 4000), ""),
    ("Backup & DR", "Cross-region copy transfer", "GB", (0.02,) * 3, "A", (100, 500, 2000), ""),
    ("Backup & DR", "S3 CRR replica storage + transfer", "USD lump", (1,) * 3, "A", (2.7, 13.5, 67.5), "replica GB × 0.023 + GB × 0.02"),
]
NONPROD_SHARE = 0.20  # dev + staging, scheduled shutdown outside office hours (assumption)
OPT = {"Compute": 0.20, "Database": 0.30, "AI inference": 0.25, "Observability": 0.25}  # Savings Plans / RIs / caching+routing / log tuning


def compute():
    res = {k: {"lines": [], "by_cat": {}} for k in "SML"}
    for cat, item, unit, prices, basis, qtys, note in ITEMS:
        for i, k in enumerate("SML"):
            c = prices[i] * qtys[i] * REGION_FACTOR
            res[k]["lines"].append((cat, item, c)); res[k]["by_cat"][cat] = res[k]["by_cat"].get(cat, 0) + c
    for k in "SML":
        bc = res[k]["by_cat"]
        prod = sum(bc.values())
        nonprod = NONPROD_SHARE * (bc["Compute"] + bc["Database"] + bc["Network"])
        total = prod + nonprod
        saving = sum(bc[c] * r for c, r in OPT.items()) + nonprod * 0.2
        res[k].update(prod=prod, nonprod=nonprod, total=total, optimized=total - saving, saving=saving,
                      per_employee=total / DRIVERS["employees"]["SML".index(k)], per_workflow_ai=bc["AI inference"] / DRIVERS["ai_workflows_per_month"]["SML".index(k)])
    return res


def workbook(res):
    wb = Workbook(); navy = PatternFill("solid", fgColor="1F3A5F"); light = PatternFill("solid", fgColor="DCE7F3")
    th = Side(style="thin", color="B8C4D6"); bd = Border(left=th, right=th, top=th, bottom=th)
    wf = Font(color="FFFFFF", bold=True)
    ws = wb.active; ws.title = "README"
    for r, t in enumerate([
        "Group 26 — Multi-Agent Cloud-Native Multi-Business Enterprise Platform — Estimated AWS cost model",
        "Prepared 2026-12-11. ESTIMATE ONLY: no AWS account was opened and no resource was provisioned.",
        "Region of design: eu-central-1 (Frankfurt). Currency: USD. Monthly basis = 730 hours.",
        "Basis R = rate read on the official AWS pricing page on 2026-12-11 (generic / US East example figures; Frankfurt table not machine-readable).",
        "Basis A = planning assumption (table not readable automatically) — confirm in AWS Pricing Calculator (calculator.aws) before any use.",
        f"Regional factor applied to every unit price: {REGION_FACTOR} (assumed Frankfurt premium over US East). Change it in Assumptions!B2.",
        "Cost (USD/month) = unit price × quantity × regional factor. Non-production = share × (Compute + Database + Network).",
        "Excluded: AWS Support plan, taxes (KDV/VAT), staff, software licences, domain names, one-off migration effort.",
    ], 1):
        ws.cell(r, 1, t).font = Font(bold=(r == 1), size=12 if r == 1 else 11)
    ws.column_dimensions["A"].width = 140
    a = wb.create_sheet("Assumptions")
    a.append(["Parameter", "Value"]); a.append(["Regional factor", REGION_FACTOR]); a.append(["Non-production share", NONPROD_SHARE]); a.append(["Hours per month", H])
    for c, r in OPT.items():
        a.append([f"Optimisation saving — {c}", r])
    a.append(["Optimisation saving — non-production (scheduling)", 0.2])
    a.append([]); a.append(["Usage driver", "Small", "Medium", "High-growth"])
    for k, v in DRIVERS.items():
        a.append([k, *v])
    for row in a.iter_rows(min_row=1, max_row=1):
        for c in row: c.fill = navy; c.font = wf
    a.column_dimensions["A"].width = 52
    for col in "BCD": a.column_dimensions[col].width = 14
    for k in "SML":
        s = wb.create_sheet({"S": "Small", "M": "Medium", "L": "High-growth"}[k])
        s.append([SCEN[k]]); s["A1"].font = Font(bold=True, size=12)
        s.append(["Category", "Item", "Unit", "Unit price (USD)", "Basis", "Quantity / month", "Cost (USD/month)", "Quantity note"])
        for c in s[2]: c.fill = navy; c.font = wf; c.alignment = Alignment(wrap_text=True)
        i = "SML".index(k)
        for r, (cat, item, unit, prices, basis, qtys, note) in enumerate(ITEMS, 3):
            s.append([cat, item, unit, prices[i], basis, qtys[i], f"=D{r}*F{r}*Assumptions!$B$2", note])
            for c in s[r]: c.border = bd
            s[f"G{r}"].number_format = "#,##0.00"; s[f"F{r}"].number_format = "#,##0.##"
        last = 2 + len(ITEMS); r = last + 2
        cats = list(dict.fromkeys(x[0] for x in ITEMS))
        s.cell(r, 1, "Subtotals by category").font = Font(bold=True); r += 1
        first_sub = r
        for cat in cats:
            s.cell(r, 1, cat); s.cell(r, 7, f'=SUMIF(A3:A{last},A{r},G3:G{last})').number_format = "#,##0.00"; r += 1
        s.cell(r, 1, "Production subtotal").font = Font(bold=True); s.cell(r, 7, f"=SUM(G{first_sub}:G{r-1})").number_format = "#,##0.00"; prod_r = r; r += 1
        comp = {c: first_sub + cats.index(c) for c in cats}
        s.cell(r, 1, "Non-production (dev + staging)"); s.cell(r, 7, f"=Assumptions!$B$3*(G{comp['Compute']}+G{comp['Database']}+G{comp['Network']})").number_format = "#,##0.00"; np_r = r; r += 1
        s.cell(r, 1, "TOTAL estimated monthly cost").font = Font(bold=True); s.cell(r, 7, f"=G{prod_r}+G{np_r}").number_format = "#,##0.00"; tot_r = r
        for c in s[r]: c.fill = light
        r += 1
        s.cell(r, 1, "Annual (× 12)"); s.cell(r, 7, f"=G{tot_r}*12").number_format = "#,##0"; r += 1
        sav = "+".join(f"G{comp[c]}*Assumptions!B{5 + list(OPT).index(c)}" for c in OPT) + f"+G{np_r}*Assumptions!B{5 + len(OPT)}"
        s.cell(r, 1, "Optimised monthly (Savings Plans, RIs, model routing/caching, log tuning)").font = Font(bold=True)
        s.cell(r, 7, f"=G{tot_r}-({sav})").number_format = "#,##0.00"
        s.column_dimensions["A"].width = 18; s.column_dimensions["B"].width = 46; s.column_dimensions["C"].width = 18
        for col in "DEFG": s.column_dimensions[col].width = 15
        s.column_dimensions["H"].width = 40; s.freeze_panes = "A3"
    # summary
    sm = wb.create_sheet("Summary", 1)
    sm.append(["Scenario", "Production", "Non-production", "Total / month", "Optimised / month", "Annual (total)", "Per employee / month", "AI cost per workflow"])
    for c in sm[1]: c.fill = navy; c.font = wf; c.alignment = Alignment(wrap_text=True)
    for k in "SML":
        d = res[k]
        sm.append([SCEN[k], round(d["prod"], 2), round(d["nonprod"], 2), round(d["total"], 2), round(d["optimized"], 2), round(d["total"] * 12), round(d["per_employee"], 2), round(d["per_workflow_ai"], 4)])
    sm.append([]); sm.append(["Values on this sheet are computed by build/cost_model.py; scenario sheets hold live formulas that reproduce them."])
    sm.column_dimensions["A"].width = 52
    for i in range(2, 9): sm.column_dimensions[get_column_letter(i)].width = 16
    # SLA sheet
    sl = wb.create_sheet("SLA")
    sl.append(["Service on critical API path", "Published monthly uptime commitment (AWS SLA page, read 2026-12-11)"])
    for c in sl[1]: c.fill = navy; c.font = wf
    sla = [("Amazon CloudFront", 0.999), ("Amazon API Gateway", 0.9995), ("Elastic Load Balancing (multi-AZ)", 0.9999), ("Amazon ECS on Fargate (multi-AZ)", 0.9999), ("Amazon RDS Multi-AZ", 0.9995), ("Amazon Cognito (Essentials)", 0.999)]
    for n, v in sla:
        sl.append([n, v]); sl.cell(sl.max_row, 2).number_format = "0.00%"
    sl.append(["Composite (serial product)", f"=PRODUCT(B2:B{sl.max_row})"]); sl.cell(sl.max_row, 2).number_format = "0.000%"
    sl.append(["Allowed downtime / 30-day month (minutes)", f"=(1-B{sl.max_row})*30*24*60"]); sl.cell(sl.max_row, 2).number_format = "0"
    sl.column_dimensions["A"].width = 44; sl.column_dimensions["B"].width = 60
    p = os.path.join(OUTDIR, "Cost_Analysis.xlsx"); wb.save(p); print("saved", p)


if __name__ == "__main__":
    r = compute()
    for k in "SML":
        print(k, {c: round(v) for c, v in r[k]["by_cat"].items()}, "TOTAL", round(r[k]["total"]), "OPT", round(r[k]["optimized"]))
    json.dump(r, open(os.path.join(HERE, "cost_results.json"), "w"), indent=1)
    workbook(r)
