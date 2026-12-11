<div align="center">

# Multi-Agent Cloud-Native Multi-Business Enterprise Platform

**AWS-First · Cloud-Agnostic · Modular · Shared Enterprise Cloud Architecture**

Biruni University — Computer Engineering — *Bulut Bilişim (Cloud Computing)*, Fall 2026 — **Group 26**

![AWS](https://img.shields.io/badge/AWS-eu--central--1-1F3A5F?logo=amazonaws)
![Python](https://img.shields.io/badge/Python-3.10-4A6FA5?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-MVP-4A6FA5?logo=fastapi&logoColor=white)
![Tests](https://img.shields.io/badge/tests-15%20passed-2e7d32)
![Status](https://img.shields.io/badge/deployment-design%20only-6B7280)

</div>

> **Official topic:** *Şirket İçi Multi Agent Tabanlı Otomasyon (kendi projemiz)*
>
> This repository contains a **cloud architecture design**. No real AWS resources were created and nothing was deployed or benchmarked. The MVP is a **local simulation** with deterministic mock agents and synthetic data.

## 👥 Team
| Name | Student ID |
|---|---|
| Mohammadparsa Malek | 230404929 |
| Zahra Esparghami | 230404904 |
| Nardin Farisasl | 230404956 |

## 📄 Main deliverable
**[Technical Report (PDF)](docs/report/26_MultiAgentEnterprisePlatform_TechnicalReport.pdf)** · [DOCX](docs/report/26_MultiAgentEnterprisePlatform_TechnicalReport.docx) · [Presentation (PPTX)](docs/presentation/26_MultiAgentEnterprisePlatform_Presentation.pptx) · [Cost Analysis (XLSX)](docs/cost-analysis/Cost_Analysis.xlsx)

## 🧭 Overview
A shared cloud platform for a multi-business technology company: **20 business units** on one AWS-first infrastructure, coordinated by **22 logical AI agents**.
- **AI proposes, deterministic services execute.** High-risk actions need human approval (Step Functions `waitForTaskToken`).
- Modular monolith (bounded context per department) plus separate agent workers on **ECS Fargate across 2 AZs**.
- Zero Trust security, KMS per department, PostgreSQL RLS, Bedrock Guardrails, KVKK/GDPR EU data residency.
- Ports & Adapters keep business logic free of cloud SDKs (Azure/GCP are future options only).

## 🏗️ Architecture
### Overall system
![Overall](diagrams/02_overall_system_architecture.png)
### AWS infrastructure
![AWS](diagrams/03_aws_infrastructure_architecture.png)
### Multi-agent layer
![Agents](diagrams/04_multi_agent_architecture.png)

<details><summary><b>All 14 diagrams</b></summary>

| # | Diagram |
|---|---|
| 01 | [Enterprise business architecture](diagrams/01_enterprise_business_architecture.png) |
| 02 | [Overall system architecture](diagrams/02_overall_system_architecture.png) |
| 03 | [AWS infrastructure](diagrams/03_aws_infrastructure_architecture.png) |
| 04 | [Multi-agent architecture](diagrams/04_multi_agent_architecture.png) |
| 05 | [Cloud-agnostic abstraction](diagrams/05_cloud_agnostic_abstraction.png) |
| 06 | [Network & security](diagrams/06_network_security_architecture.png) |
| 07 | [Data flow (DFD)](diagrams/07_data_flow_diagram.png) |
| 08 | [Entity relationship (ER)](diagrams/08_entity_relationship_diagram.png) |
| 09 | [Agent communication sequence](diagrams/09_agent_communication_sequence.png) |
| 10 | [End-to-end workflows A–E](diagrams/10_end_to_end_business_workflows.png) |
| 11 | [Scalability & load balancing](diagrams/11_scalability_load_balancing.png) |
| 12 | [High availability & DR](diagrams/12_high_availability_disaster_recovery.png) |
| 13 | [Deployment architecture](diagrams/13_deployment_architecture.png) |
| 14 | [MVP architecture](diagrams/14_mvp_architecture.png) |

SVG versions are next to each PNG.
</details>

## 📊 Key figures (estimates)
| | Small | Medium | High-growth |
|---|---|---|---|
| Employees (assumption) | 200 | 1,000 | 5,000 |
| Monthly cost (USD) | ~1,613 | ~5,689 | ~24,735 |
| Optimised (USD) | ~1,323 | ~4,539 | ~19,583 |

- Composite AWS SLA on the critical path ≈ **99.68%** → internal SLO **99.9%**, external SLA **99.5%**
- AZ loss: RTO < 5 min, RPO ≈ 0 · Region loss (backup-and-restore → eu-west-1): RTO ≤ 8 h, RPO ≤ 1 h

*Prices are partly assumptions (regional factor 1.10); check them in the AWS Pricing Calculator. See [QA report](docs/supporting/QA_Report.md).*

## 💻 Local MVP (simulation)
```bash
cd mvp
pip install -r requirements.txt
uvicorn app.main:app --port 8000   # http://localhost:8000
python -m pytest -q                # 15 tests
```
It covers scenarios A–E, human approval, idempotency, retries → DLQ, prompt-injection blocking, RBAC and a hash-chained audit log. Details: [mvp/README.md](mvp/README.md) · [Demo scenarios](docs/supporting/Demo_Scenarios.md)

![MVP](docs/supporting/MVP_Screenshots/dashboard.png)

## 📁 Repository structure
```
├── docs/
│   ├── report/          Technical report (PDF + DOCX)
│   ├── presentation/    17-slide PPTX with speaker notes
│   ├── cost-analysis/   Cost model workbook
│   └── supporting/      RTM, references, test & QA reports, screenshots
├── diagrams/            14 architecture diagrams (PNG + SVG)
├── mvp/                 Local FastAPI simulation + tests
└── scripts/             Generators for the report, diagrams, cost model and slides
```
> `scripts/` reproduces the documents. The AWS icon set is not included; download the official [AWS Architecture Icons](https://aws.amazon.com/architecture/icons/) into `scripts/icons/` to rebuild the diagrams.

## 📚 References
See [docs/supporting/References.md](docs/supporting/References.md).

---
<sub>Academic project — Biruni University, 2026. Not affiliated with Amazon Web Services.</sub>
