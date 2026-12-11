"""Builds the 16:9 presentation with speaker notes (consistent with the report)."""
import json, os
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DIAG = os.path.join(HERE, "..", "deliverables", "02_Architecture_Diagrams")
SHOTS = os.path.join(HERE, "..", "deliverables", "04_Supporting_Documents", "MVP_Screenshots")
OUT = os.path.join(HERE, "..", "deliverables", "06_Presentation"); os.makedirs(OUT, exist_ok=True)
cost = json.load(open(os.path.join(HERE, "cost_results.json")))
NAVY, MID, LIGHT, GRAY, WHITE = RGBColor(0x1F, 0x3A, 0x5F), RGBColor(0x4A, 0x6F, 0xA5), RGBColor(0xDC, 0xE7, 0xF3), RGBColor(0x6B, 0x72, 0x80), RGBColor(255, 255, 255)
usd = lambda v: f"{v:,.0f}"

prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BL = prs.slide_layouts[6]
W, H = prs.slide_width, prs.slide_height
n = [0]


def text(slide, x, y, w, h, t, size=18, color=RGBColor(0x11, 0x18, 0x27), bold=False, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(x, y, w, h); tf = tb.text_frame; tf.word_wrap = True
    for i, line in enumerate(t.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line; p.alignment = align
        for r in p.runs:
            r.font.size = Pt(size); r.font.color.rgb = color; r.font.bold = bold; r.font.name = "Calibri"
        p.space_after = Pt(6)
    return tb


def base(title, section=""):
    s = prs.slides.add_slide(BL); n[0] += 1
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Inches(0.95)); bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
    text(s, Inches(0.5), Inches(0.17), Inches(11), Inches(0.7), title, 26, WHITE, True)
    text(s, Inches(0.5), Inches(7.05), Inches(9), Inches(0.35), "Group 26 · Multi-Agent Cloud-Native Multi-Business Enterprise Platform · Bulut Bilişim, Fall 2026", 10, GRAY)
    text(s, Inches(12.2), Inches(7.05), Inches(0.8), Inches(0.35), str(n[0]), 10, GRAY, align=PP_ALIGN.RIGHT)
    if section:
        text(s, Inches(10.0), Inches(0.3), Inches(3.0), Inches(0.5), section, 12, LIGHT, align=PP_ALIGN.RIGHT)
    return s


def bullets(s, items, x=Inches(0.6), y=Inches(1.3), w=Inches(12), size=19):
    return text(s, x, y, w, Inches(5.5), "\n".join("• " + i for i in items), size)


def pic(s, path, x, y, maxw, maxh):
    im = Image.open(path); r = min(maxw / im.width, maxh / im.height)
    s.shapes.add_picture(path, int(x + (maxw - im.width * r) / 2), int(y), int(im.width * r), int(im.height * r))


def notes(s, t):
    s.notes_slide.notes_text_frame.text = t


# 1 title
s = prs.slides.add_slide(BL); n[0] += 1
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H); bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
text(s, Inches(0.8), Inches(1.2), Inches(11.5), Inches(0.5), "BIRUNI UNIVERSITY · COMPUTER ENGINEERING · BULUT BİLİŞİM · FALL 2026", 14, LIGHT, True)
text(s, Inches(0.8), Inches(2.0), Inches(11.5), Inches(1.6), "Multi-Agent Cloud-Native\nMulti-Business Enterprise Platform", 40, WHITE, True)
text(s, Inches(0.8), Inches(3.9), Inches(11.5), Inches(0.5), "Official topic: Şirket İçi Multi Agent Tabanlı Otomasyon (kendi projemiz)", 18, LIGHT)
text(s, Inches(0.8), Inches(4.4), Inches(11.5), Inches(0.5), "AWS-First · Cloud-Agnostic · Modular · Shared Enterprise Cloud Architecture", 18, LIGHT)
text(s, Inches(0.8), Inches(5.5), Inches(11.5), Inches(1.2), "Group 26  —  Mohammadparsa Malek (230404929) · Zahra Esparghami (230404904) · Nardin Farisasl (230404956)", 16, WHITE)
notes(s, "Konuşmacı: Mohammadparsa. Merhaba, biz 26. grubuz. Resmi konumuz şirket içi multi-agent tabanlı otomasyon. Bu konuyu, birçok iş modeline sahip bir teknoloji şirketinin tüm birimlerini tek bir paylaşımlı bulut platformunda birleştiren kurumsal bir mimari olarak ele aldık. Tasarım AWS-First ve cloud-agnostic. Gerçek deployment yapmadık; değerlendirme mimari üzerinden.")

# 2 problem
s = base("Problem & Objective", "1 · Introduction")
bullets(s, ["Multi-business tech company: software, AI, SaaS, physical products, B2B consulting, digital transformation, marketing, e-commerce",
            "Today: siloed tools per department → duplicated customer data, resource conflicts, e-mail-driven processes, lost audit trail, slow decisions",
            "Uncontrolled LLM use adds risk: data leakage, prompt injection, hallucination, unauthorised financial/legal actions",
            "Objective: one shared, scalable, secure, highly available and cost-justified cloud platform for all 20 units, with human-supervised AI agents",
            "Vision: One Enterprise Ecosystem · Multiple Business Units · One Shared Cloud Infrastructure · Coordinated AI Agents"])
notes(s, "Konuşmacı: Mohammadparsa. Problem, departmanların ayrı araçlar kullanması ve kontrolsüz yapay zekâ riskleri. Amaç, tüm birimleri tek platformda birleştirmek ve yapay zekâyı insan denetimiyle kullanmak.")

# 3 business architecture
s = base("Enterprise Business Architecture — 20 units", "Scope")
pic(s, os.path.join(DIAG, "01_enterprise_business_architecture.png"), Inches(0.5), Inches(1.15), Inches(12.3), Inches(5.8))
notes(s, "Konuşmacı: Mohammadparsa. 8 çekirdek iş birimi, 6 kurumsal destek birimi ve 6 paylaşımlı teknoloji alanı. Hiçbir birim kapsam dışında değil; her birinin hedefi, verisi, ajanı ve KPI'ları raporun Ek A'sında.")

# 4 requirements
s = base("System Requirements (excerpt)", "2 · Requirements")
bullets(s, ["24 functional requirements (FR-001…FR-024): SSO+MFA, RBAC/ABAC, workflows, agent coordination, CRM, orders, inventory, projects, resource allocation, documents, finance, analytics, notifications, human approval, audit, RAG, integrations",
            "15 measurable NFRs: read p95 ≤ 300 ms · AI stage p95 ≤ 60 s · 3× peak without code change · core API SLO 99.9 % · AZ loss RTO ≤ 5 min · region RTO ≤ 8 h / RPO ≤ 1 h",
            "Security & privacy: TLS 1.2+, KMS, least privilege, KVKK/GDPR with EU data residency",
            "Cost: AI cost ≤ 0.10 USD per workflow, budget alarms at 80 / 100 %",
            "Load assumptions: 200 / 1,000 / 5,000 employees — design assumptions, not measurements"], size=17)
notes(s, "Konuşmacı: Zahra. Gereksinimler benzersiz kimlikli ve test edilebilir. Hoca sayısal değer vermediği için gerekçeli tasarım varsayımları kullandık. Gereksinim izlenebilirlik matrisi Ek D'de.")

# 5 overall architecture
s = base("Overall System Architecture", "3 · Architecture")
pic(s, os.path.join(DIAG, "02_overall_system_architecture.png"), Inches(0.4), Inches(1.1), Inches(12.5), Inches(5.85))
notes(s, "Konuşmacı: Zahra. Altı katman: erişim, departman alan servisleri, iş akışı ve mesajlaşma, multi-agent katman, veri platformu, bulut soyutlama. Numaralar Senaryo A'nın veri akışını gösteriyor. Modüler monolit seçtik: küçük ekip için mikroservis yükünü azaltıyor.")

# 6 AWS
s = base("AWS Reference Infrastructure (eu-central-1, 2 AZ)", "3 · Architecture")
pic(s, os.path.join(DIAG, "03_aws_infrastructure_architecture.png"), Inches(0.4), Inches(1.05), Inches(12.5), Inches(5.95))
notes(s, "Konuşmacı: Zahra. CloudFront+WAF kenarda; API Gateway JWT doğrular, VPC Link ile internal ALB'ye gider; ECS Fargate iki AZ'de özel alt ağlarda. Yönetilen servisler VPC dışında, VPC endpoint ile erişiliyor. NAT sadece partner API çıkışı için. Her servisin tek sorumluluğu var; görev tekrarı yok.")

# 7 multi-agent
s = base("Multi-Agent AI Architecture", "3 · Multi-Agent")
pic(s, os.path.join(DIAG, "04_multi_agent_architecture.png"), Inches(0.4), Inches(1.05), Inches(12.5), Inches(5.95))
notes(s, "Konuşmacı: Nardin. 22 mantıksal rol, 3 fiziksel ECS servisi. En önemli karar: yapay zekâ yalnızca öneri üretir; durum değiştiren işlemler deterministik alan servislerinde ve yüksek riskte insan onayından sonra yapılır. Yeniden deneme, zaman aşımı, DLQ, idempotency ve prompt injection koruması var.")

# 8 sequence
s = base("Agent Communication — Scenario A sequence", "3 · Multi-Agent")
pic(s, os.path.join(DIAG, "09_agent_communication_sequence.png"), Inches(0.5), Inches(1.1), Inches(12.3), Inches(5.85))
notes(s, "Konuşmacı: Nardin. B2B talebinden onaylı teklife: 202 Accepted, Step Functions, SQS, paralel ajanlar, politika kontrolü, waitForTaskToken ile onay beklemesi; onaydan önce hiçbir dış yan etki yok.")

# 9 workflows
s = base("End-to-End Business Workflows A–E", "Workflows")
pic(s, os.path.join(DIAG, "10_end_to_end_business_workflows.png"), Inches(0.4), Inches(1.1), Inches(12.5), Inches(5.85))
notes(s, "Konuşmacı: Nardin. Beş senaryo: yeni B2B müşteri, ürün geliştirme, e-ticaret siparişi, dijital dönüşüm, yönetici karar desteği. Her birinde onay kapısı, hata yönetimi ve çıktı tanımlı (Ek C). Beşi de MVP'de çalışıyor.")

# 10 cloud agnostic
s = base("Cloud-Agnostic Strategy — Ports & Adapters", "3 · Technology")
pic(s, os.path.join(DIAG, "05_cloud_agnostic_abstraction.png"), Inches(0.6), Inches(1.1), Inches(12.1), Inches(5.0))
text(s, Inches(0.6), Inches(6.3), Inches(12), Inches(0.7), "Abstraction reduces — it does not eliminate — lock-in: IAM, networking, workflow semantics and model behaviour remain provider-specific.", 15, NAVY, True)
notes(s, "Konuşmacı: Zahra. İş mantığı bulut SDK'sı içermiyor; AWS adaptörleri hedef, Azure ve GCP sadece gelecekteki seçenek. Aynı anda çoklu bulut kullanmıyoruz. Önemli: bu yaklaşım bağımlılığı azaltır ama ortadan kaldırmaz.")

# 11 scalability
s = base("Scalability, Availability & Reliability", "4 · SAR")
pic(s, os.path.join(DIAG, "12_high_availability_disaster_recovery.png"), Inches(0.4), Inches(1.1), Inches(7.6), Inches(4.2))
text(s, Inches(8.2), Inches(1.2), Inches(4.8), Inches(5.6), "• api: target tracking (CPU 60 %), 2–12 tasks\n• agent-workers: SQS backlog / oldest-message age, 1–20 tasks\n• API throttling → 429 backpressure; circuit breaker on Bedrock\n• RDS Multi-AZ failover (≈1–2 min)\n• AZ loss: RTO < 5 min, RPO ≈ 0\n• Region loss: backup-and-restore to eu-west-1, RTO ≤ 8 h, RPO ≤ 1 h\n• AI down → core ERP/CRM still works; tasks go to human queue", 15)
notes(s, "Konuşmacı: Nardin. İstek yolu ve kuyruk yolu ayrı ölçekleniyor. Çoklu AZ ve senkron veritabanı yedeği ile AZ kaybında birkaç dakikada toparlanıyoruz. Bölgesel felakette maliyet nedeniyle backup-and-restore seçtik; pilot light daha hızlı ama daha pahalı.")

# 12 security
s = base("Security Architecture — Zero Trust, defense in depth", "5 · Security")
pic(s, os.path.join(DIAG, "06_network_security_architecture.png"), Inches(0.4), Inches(1.05), Inches(12.5), Inches(5.95))
notes(s, "Konuşmacı: Mohammadparsa. Beş katman: kenar, kimlik ve API, VPC segmentasyonu, veri koruma ve tespit, yapay zekâya özel korumalar. SSO+MFA, RBAC+ABAC, PostgreSQL RLS, departman bazlı KMS anahtarları, KVKK/GDPR için AB veri yerleşimi. Tehdit modeli STRIDE ve OWASP LLM Top 10'a göre.")

# 13 cost
s = base("Cost Analysis (estimate, USD / month)", "6 · Cost & SLA")
rows = [("Category", "Small", "Medium", "High-growth")]
for c in ["Compute", "Database", "Network", "AI inference", "Security", "Observability", "Backup & DR"]:
    rows.append((c, *[usd(cost[k]["by_cat"][c]) for k in "SML"]))
rows += [("TOTAL (incl. non-prod)", *[usd(cost[k]["total"]) for k in "SML"]), ("Optimised", *[usd(cost[k]["optimized"]) for k in "SML"])]
tb = s.shapes.add_table(len(rows), 4, Inches(0.6), Inches(1.2), Inches(7.4), Inches(4.8)).table
for i, r in enumerate(rows):
    for j, v in enumerate(r):
        c = tb.cell(i, j); c.text = str(v)
        p = c.text_frame.paragraphs[0]; p.runs[0].font.size = Pt(14); p.alignment = PP_ALIGN.RIGHT if j else PP_ALIGN.LEFT
        c.fill.solid(); c.fill.fore_color.rgb = NAVY if i == 0 else (LIGHT if i >= len(rows) - 2 else WHITE)
        p.runs[0].font.color.rgb = WHITE if i == 0 else RGBColor(0x11, 0x18, 0x27); p.runs[0].font.bold = i == 0 or i >= len(rows) - 2
text(s, Inches(8.3), Inches(1.2), Inches(4.7), Inches(5.6), "• Formula: unit price × quantity × 1.10 regional factor\n• Prices read on AWS pricing pages 11 Dec 2026 (generic/US East) + documented assumptions — verify in AWS Pricing Calculator\n• AI inference is the largest item → model routing, prompt/semantic caching\n• Savings Plans, RDS RIs, log tuning, non-prod scheduling\n• Full live-formula workbook: Cost_Analysis.xlsx", 15)
notes(s, "Konuşmacı: Zahra. Bunlar tahmin, teklif değil. Fiyatlar resmi sayfalardan okundu ama Frankfurt tablosu otomatik okunamadı; bunu raporda açıkça belirttik ve 1,10 bölgesel katsayı uyguladık. En büyük kalem yapay zekâ çıkarımı; bu yüzden FinOps önceliği model yönlendirme ve önbellekleme.")

# 14 SLA
s = base("SLA vs. SLO", "6 · Cost & SLA")
bullets(s, ["AWS SLAs are credit commitments, not our availability guarantee",
            "Critical path: CloudFront 99.9 · API Gateway 99.95 · ELB 99.99 · ECS 99.99 · RDS Multi-AZ 99.95 · Cognito 99.9 (%)",
            "Composite contractual floor = product ≈ 99.68 % (≈ 138 min / month)",
            "Internal SLO: core API 99.9 %, AI workflow subsystem 99.5 % — tracked with error budgets",
            "External SLA offered to B2B customers: 99.5 % with service credits (kept below the AWS composite floor)"])
notes(s, "Konuşmacı: Mohammadparsa. SLA ile SLO'yu karıştırmadık. Seri servislerin bileşik SLA'sı yaklaşık yüzde 99,68. Bu yüzden müşteriye yüzde 99,5 taahhüt ediyoruz, içeride yüzde 99,9 hedefliyoruz.")

# 15 MVP
s = base("Local MVP Demonstration (simulation)", "Demo")
pic(s, os.path.join(SHOTS, "approvals.png"), Inches(0.4), Inches(1.15), Inches(7.6), Inches(5.0))
text(s, Inches(8.2), Inches(1.2), Inches(4.8), Inches(5.6), "• FastAPI + SQLite + vanilla JS, 13 views, all 20 departments\n• 22 deterministic mock agents — no real LLM, no AWS\n• Scenarios A–E run end to end\n• Human approval with separation of duties\n• Idempotency, retries → DLQ, prompt-injection blocking, RBAC, hash-chained audit\n• 15 / 15 automated tests pass", 15)
notes(s, "Konuşmacı: Nardin. Canlı demo: Workflow Management'tan Senaryo A'yı başlatın, Approval Center'da rolü sales_manager ve kullanıcıyı farklı yapıp onaylayın; ardından prompt injection butonunu deneyin. Hoca kod beklemiyor; bu yalnızca mimari mantığı göstermek için bir simülasyon.")

# 16 trade-offs
s = base("Architectural Trade-offs & Limitations", "7 · Discussion")
bullets(s, ["Modular monolith + separate agent workers vs. 20 microservices → lower operational load, later split possible",
            "ECS Fargate vs. EKS / EC2 / Lambda-only → no node management, supports long agent tasks",
            "Step Functions + own agent graph vs. fully managed agents → durable state & audit, lower lock-in",
            "Single cloud (AWS-first) vs. active multi-cloud → avoids triple skills & egress cost",
            "Backup-and-restore DR vs. pilot light → lower cost, RTO ≤ 8 h",
            "Limitations: nothing measured; prices partly assumed; LLM behaviour probabilistic; MVP has no real auth / LLM / cloud adapters"], size=17)
notes(s, "Konuşmacı: Zahra. Her kararın bir bedeli var. Sınırlılıklarımızı açıkça yazdık: ölçülmüş değer yok, bazı fiyatlar varsayım.")

# 17 conclusion
s = base("Conclusion", "8 · Conclusion")
bullets(s, ["Complete target architecture for all 20 business units on one shared AWS-first platform",
            "22-role multi-agent layer with a strict proposal / execution boundary and human approval",
            "Multi-AZ HA, defined RTO/RPO, Zero Trust security, KVKK/GDPR-aware data design",
            f"Estimated ≈ {usd(cost['S']['total'])} / {usd(cost['M']['total'])} / {usd(cost['L']['total'])} USD per month for the three scenarios",
            "Next steps: Pricing Calculator validation, IaC prototype, load & chaos tests, real-LLM evaluation",
            "Thank you — questions?"])
notes(s, "Konuşmacı: Mohammadparsa. Özetle: tüm birimleri kapsayan, güvenli ve maliyeti gerekçelendirilmiş bir mimari. Teşekkürler, sorularınızı alabiliriz.")

p = os.path.join(OUT, "26_MultiAgentEnterprisePlatform_Presentation.pptx"); prs.save(p); print("saved", p, n[0], "slides")
