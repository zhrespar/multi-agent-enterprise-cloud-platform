"""Builds the Group 26 technical report (DOCX) on top of the instructor's Word template."""
import copy, json, os
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor
from docx_helpers import NAVY, GRAY, Report

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
TEMPLATE = os.path.join(ROOT, "BLG", "Bulut_Bilisim_Technical_Report_Template.docx")
DIAG = os.path.join(HERE, "..", "deliverables", "02_Architecture_Diagrams")
SHOTS = os.path.join(HERE, "..", "deliverables", "04_Supporting_Documents", "MVP_Screenshots")
OUT = os.path.join(HERE, "..", "deliverables", "01_Mandatory_Submission")
os.makedirs(OUT, exist_ok=True)
NAME = "26_MultiAgentEnterprisePlatform_TechnicalReport"
cost = json.load(open(os.path.join(HERE, "cost_results.json")))
D = lambda n: os.path.join(DIAG, n + ".png")
usd = lambda v: f"{v:,.0f}".replace(",", ".")  # Turkish thousands separator

R = Report(TEMPLATE)
doc = R.d

# ===================================================================== COVER (template paragraphs kept)
P = doc.paragraphs
fill = {
    2: "Project Title: Multi-Agent Cloud-Native Multi-Business Enterprise Platform",
    3: "Group Number: 26",
    5: "Mohammadparsa Malek – 230404929",
    6: "Zahra Esparghami – 230404904",
    7: "Nardin Farisasl – 230404956",
    11: "Submission Date: 14.12.2026",
}
for i, t in fill.items():
    for r in P[i].runs[1:]:
        r.text = ""
    P[i].runs[0].text = t
# remove 4th-student line and template note
for i in (13, 12, 8):
    e = P[i]._element; e.getparent().remove(e)
P = doc.paragraphs
# insert official topic + architecture strategy + university after project title
def insert_after(par, text, bold=False, size=None, color=None, italic=False):
    new = copy.deepcopy(par._element); par._element.addnext(new)
    from docx.text.paragraph import Paragraph
    np_ = Paragraph(new, par._parent)
    for r in np_.runs[1:]:
        r._element.getparent().remove(r._element)
    np_.runs[0].text = text; np_.runs[0].bold = bold; np_.runs[0].italic = italic
    if size: np_.runs[0].font.size = Pt(size)
    if color: np_.runs[0].font.color.rgb = color
    return np_
x = insert_after(P[2], "Official Project Topic: Şirket İçi Multi Agent Tabanlı Otomasyon (kendi projemiz)")
x = insert_after(x, "Architecture Strategy: AWS-First, Cloud-Agnostic, Modular and Shared Enterprise Cloud Architecture")
P = doc.paragraphs
uni = insert_after(P[1], "Biruni University · Faculty of Engineering and Natural Sciences · Department of Computer Engineering", size=10, color=GRAY)
# cover page styling: spacing and final page break
for p in doc.paragraphs[:16]:
    p.paragraph_format.space_after = Pt(6)
last_cover = [p for p in doc.paragraphs if p.text.startswith("Submission Date")][0]
note = insert_after(last_cover, "Bu rapor kavramsal bir mimari tasarım çalışmasıdır. Gerçek AWS hesabı, ücretli servis, deployment veya gerçek şirket verisi kullanılmamıştır; tüm sayısal hedefler tasarım varsayımıdır. Raporla birlikte yerel olarak çalışan, simülasyon amaçlı bir MVP teslim edilmiştir.", size=8.5, color=GRAY, italic=True)
note.paragraph_format.space_before = Pt(40)
# delete everything after the cover (template body headings are re-created with the same styles and order)
body = doc.element.body
started = False
for el in list(body):
    if el is note._element:
        started = True; continue
    if started and el.tag.endswith("}p") or (started and el.tag.endswith("}tbl")):
        body.remove(el)
R.page_break()

# ===================================================================== 1 INTRODUCTION
R.h1("1. Introduction")
R.p("**Problem.** Yazılım geliştirme, yapay zekâ çözümleri, SaaS ürünleri, fiziksel ürün satışı, B2B danışmanlık, dijital dönüşüm ve pazarlama hizmetlerini aynı çatı altında yürüten çok iş modelli bir teknoloji şirketinde her birim genellikle kendi uygulamasını, veri deposunu ve onay sürecini kullanır. Bu parçalı yapı müşteri kayıtlarının tekrarına, kaynak (personel) çakışmalarına, departmanlar arası süreçlerin e-posta ile yürütülmesine, denetim izinin kaybolmasına ve yönetim kararlarının gecikmesine yol açar. Üretken yapay zekâ bu süreçleri hızlandırabilir; ancak kontrolsüz kullanılan bir LLM; yetkisiz veri erişimi, prompt injection, halüsinasyon ve izinsiz finansal/hukuki işlem riskleri getirir [5], [30].", align="j")
R.p("**Amaç.** Bu çalışmanın amacı, 20 iş ve destek biriminin tamamını tek bir paylaşımlı, ölçeklenebilir, güvenli, yüksek erişilebilir ve maliyeti gerekçelendirilebilir bulut altyapısında birleştiren; departmanlar arası iş akışlarını insan denetimli bir Multi-Agent AI katmanı ile otomatikleştiren kurumsal platformun hedef mimarisini tasarlamaktır. Vizyon: *One Enterprise Ecosystem, Multiple Business Units, One Shared Cloud Infrastructure, Coordinated AI Agents.*", align="j")
R.p("**Önerilen çözüm.** Mimari **AWS-First, Cloud-Agnostic** bir yaklaşım izler: AWS (eu-central-1, Frankfurt) referans hedef platformdur; iş mantığı ve ajan çalışma zamanı ise Ports & Adapters [16] prensibiyle sağlayıcıdan bağımsız arayüzlere bağlanır. Uygulama katmanı, departman başına bir bounded context içeren **modüler monolit** + bağımsız ölçeklenen **ajan işçileri** olarak konteynerleştirilir (ECS Fargate). Uzun süreli iş süreçleri Step Functions ile, ajan görevleri SQS kuyrukları ile, alan olayları EventBridge ile yürütülür; LLM çıkarımı Amazon Bedrock üzerinden yapılır. Temel tasarım ilkesi: **AI yalnızca öneri (proposal) üretir; durum değiştiren her işlem deterministik, yetkilendirilmiş ve denetlenen alan servislerince — gerektiğinde insan onayından sonra — yürütülür.**", align="j")
R.p("**Kapsam ve kısıtlar.** Hocanın duyurusu gereği değerlendirme mimari tasarım ve gerekçelendirme üzerinedir; hesap açma, deployment veya kod beklenmemektedir. Bu nedenle rapordaki tüm performans, kullanılabilirlik ve maliyet değerleri *tasarım hedefi / tahmin* niteliğindedir, ölçülmüş değer değildir. İsteğe bağlı olarak, mimarinin çalışma mantığını göstermek için gerçek bulut ya da gerçek LLM kullanmayan yerel bir MVP geliştirilmiş ve 15 otomatik testle doğrulanmıştır (Ek G). Önceki taslak rapor bağımsız olarak gözden geçirilmiş; departman kapsamı 15'ten 20'ye çıkarılmış, ajan rolleri ile fiziksel deployment birimleri ayrılmış, SLA–SLO karışıklığı giderilmiş, maliyet analizi formüllü üç senaryoya genişletilmiş ve yapay zekâ ile üretilmiş, teknik hata içeren posterler ana diyagramlardan çıkarılmıştır (Ek H).", align="j")
R.table([
    ["Varsayım", "Small-scale", "Medium-scale", "High-growth", "Gerekçe"],
    ["Çalışan / eşzamanlı kullanıcı (tepe)", "200 / 50", "1.000 / 250", "5.000 / 1.200", "Çok iş modelli KOBİ → büyüyen kurumsal şirket"],
    ["API isteği / ay", "3 M", "15 M", "75 M", "≈ 750 istek/çalışan/ay (dashboard + entegrasyon)"],
    ["AI iş akışı / ay (≈6 model çağrısı)", "10 bin", "50 bin", "250 bin", "Departman başına günlük 25–600 otomasyon"],
    ["İlişkisel veri / nesne depolama", "100 GB / 200 GB", "500 GB / 1 TB", "2 TB / 5 TB", "Belgeler, raporlar, denetim arşivi"],
    ["Bölge / AZ", "eu-central-1, 2 AZ", "eu-central-1, 2 AZ", "eu-central-1, 2 AZ (+3. AZ opsiyonel)", "KVKK/GDPR için AB veri yerleşimi"],
], widths=[4.2, 2.2, 2.2, 2.6, 4.2], caption="Temel tasarım varsayımları (ölçülmemiş; kapasite planlaması için)")

# ===================================================================== 2 REQUIREMENTS
R.h1("2. System Requirements")
R.p("Gereksinimler; 20 birimin iş gereksinimleri (Ek A'da birim bazında amaç, girdi/çıktı, iş akışı, ajan sorumluluğu, bağımlılık, veri izni, güvenlik ve KPI olarak ayrıntılandırılmıştır) ve platformun ortak yetenekleri olarak ayrılmıştır. Her gereksinim benzersiz kimlik ve doğrulanabilir kabul ölçütü taşır; hocanın gereksinimleri ile rapor bölümleri arasındaki izlenebilirlik Ek D'deki Requirements Traceability Matrix ile gösterilmiştir.", align="j")
R.h2("2.1 Functional Requirements")
FR = [
    ["ID", "Gereksinim", "Kabul ölçütü (test edilebilir)"],
    ["FR-001", "Kimlik doğrulama: kurumsal IdP ile SSO (OIDC/SAML), tüm çalışanlar için MFA", "MFA'sız oturum reddedilir; onaylayıcı/admin için MFA zorunlu"],
    ["FR-002", "Yetkilendirme: RBAC + ABAC (rol × departman × veri sınıfı × sahiplik)", "Yetkisiz istek 403 döner ve denetim kaydı oluşur"],
    ["FR-003", "Departman yönetimi: 20 birim, maliyet merkezi, sorumlu, bütçe", "CRUD; birim silme yalnızca admin + onay"],
    ["FR-004", "İş akışı otomasyonu: ardışık/paralel adımlı departmanlar arası süreçler", "Her akışın durumu API ile sorgulanabilir (202 + workflow_id)"],
    ["FR-005", "Ajan koordinasyonu: Orchestrator talebi tipli görevlere (DAG) böler", "Her görevde task_id, ajan, son tarih, idempotency anahtarı"],
    ["FR-006", "Ürün yönetimi: fikir → Ar-Ge → geliştirme → lansman (SaaS/fiziksel/hizmet)", "Lansman yalnızca yönetici onayından sonra"],
    ["FR-007", "Müşteri yönetimi (CRM): B2B/B2C hesap, kişi, fırsat, açık rıza bayrağı", "Rızasız iletişim taslağı gönderilemez"],
    ["FR-008", "Satış ve sipariş: teklif, sipariş, upsell/cross-sell önerisi", "Aynı idempotency anahtarı ile ikinci sipariş oluşmaz"],
    ["FR-009", "Stok: seviye, rezervasyon, yeniden sipariş önerisi", "Serbest stoktan fazla rezervasyon yapılamaz"],
    ["FR-010", "Proje yönetimi: proje, faz, görev, kilometre taşı, ilerleme", "Proje planı PMO ajanınca taslaklanır, PM onaylar"],
    ["FR-011", "Kaynak planlama: yetkinlik ve doluluk oranına göre ekip önerisi", "Doluluk > %80 olan personel önerilmez"],
    ["FR-012", "Belge yönetimi: yükleme, sınıflandırma, sürümleme, saklama süresi", "Her belge sınıf etiketi ve sahip departman taşır"],
    ["FR-013", "Finansal raporlama: fatura, bütçe, birim bazında kâr/zarar", "Fiyatlar deterministik servisçe hesaplanır (LLM değil)"],
    ["FR-014", "Analitik: departman ve yönetici KPI panoları", "Okuma modelleri ≤ 15 dk gecikmeyle güncellenir"],
    ["FR-015", "Bildirim: uygulama içi + e-posta (onay, SLA ihlali, hata)", "Onay talebi ≤ 1 dk içinde bildirilir"],
    ["FR-016", "İnsan onayı: risk politikası, MFA step-up, düzenle/onayla/reddet, zaman aşımında yükseltme", "Onay öncesi dış yan etki = 0; talep sahibi kendi talebini onaylayamaz"],
    ["FR-017", "Denetim ve uyum: kullanıcı, ajan ve admin işlemleri için değiştirilemez kayıt", "Hash zinciri doğrulanabilir; denetçi dışa aktarımı"],
    ["FR-018", "Bilgi tabanı / RAG: izin filtreli arama, kaynak gösterimi", "Kullanıcının göremediği belge parçası yanıtta yer almaz"],
    ["FR-019", "Entegrasyon: ödeme, kargo, e-posta, ERP adaptörleri; partner API (OAuth2)", "Outbox ile en-az-bir-kez + idempotent tüketici"],
    ["FR-020", "Müşteri desteği: talep, AI taslak yanıt, eskalasyon", "Dış yanıt politika kontrolünden geçmeden gönderilmez"],
    ["FR-021", "İK: yetkinlik profili, izin, işe alım hattı", "Maaş verisi yalnızca İK rolüne görünür"],
    ["FR-022", "Satın alma: tedarikçi, satın alma talebi, PO taslağı", "PO yalnızca onay sonrası tedarikçiye iletilir"],
    ["FR-023", "Ajan yönetimi: etkinleştirme, prompt/araç sürümleme, bütçe", "Sürüm değişikliği değerlendirme setini geçmeden yayınlanmaz"],
    ["FR-024", "İzleme konsolu: kuyruk derinliği, DLQ, token kullanımı, departman maliyeti", "Metrikler ≤ 1 dk gecikme"],
]
R.table(FR, widths=[1.4, 7.6, 6.4], size=7.5, caption="Fonksiyonel gereksinimler")
R.h2("2.2 Non-Functional Requirements")
R.p("Performans, kullanıcı sayısı ve SLA değerleri hoca tarafından verilmediğinden aşağıdaki hedefler Tablo 1'deki yük varsayımlarına dayanan gerekçeli tasarım kararlarıdır. Erişilebilirlik hedefi (SLO) ile AWS'nin sözleşmesel SLA değerleri bilinçli olarak ayrılmıştır (Bölüm 6.3).", align="j")
NFR = [
    ["ID", "Kategori", "Ölçülebilir hedef", "Doğrulama yöntemi"],
    ["NFR-001", "Performans", "Okuma API p95 ≤ 300 ms, yazma p95 ≤ 800 ms (AI hariç), tepe yükte", "Yük testi (k6), ALB/X-Ray metrikleri"],
    ["NFR-002", "AI gecikmesi", "Etkileşimli asistan ilk token p95 ≤ 3 sn; asenkron ajan aşaması p95 ≤ 60 sn", "Ajan izleri, eval suite"],
    ["NFR-003", "Ölçeklenebilirlik", "Normal tepenin 3 katını kod değişikliği olmadan karşılama; scale-out ≤ 3 dk", "Ani yük testi, otomatik ölçekleme olayları"],
    ["NFR-004", "Erişilebilirlik", "Çekirdek API SLO %99,9 / ay; AI iş akışı alt sistemi %99,5 / ay", "SLI: başarılı istek oranı (ALB 5xx hariç)"],
    ["NFR-005", "Güvenilirlik", "İş akışlarının ≥ %99'u başarıyla veya tanımlı insan devri ile sonlanır; çift yan etki = 0", "DLQ oranı, idempotency testleri"],
    ["NFR-006", "Felaket kurtarma", "AZ kaybı RTO ≤ 5 dk, RPO ≈ 0; bölge kaybı RTO ≤ 8 sa, RPO ≤ 1 sa", "Üç ayda bir geri yükleme tatbikatı"],
    ["NFR-007", "Güvenlik", "TLS 1.2+, KMS ile durağan şifreleme, MFA, en az ayrıcalık; kritik bulgu = 0", "SAST/SCA, IAM Access Analyzer, pentest"],
    ["NFR-008", "Gizlilik", "KVKK/GDPR: veri minimizasyonu, AB veri yerleşimi, ilgili kişi taleplerine ≤ 30 gün", "Veri envanteri, DPIA, Macie taraması"],
    ["NFR-009", "Denetlenebilirlik", "Durum değiştiren işlemlerin %100'ü denetlenir; 1 yıl sıcak + finans için 10 yıl arşiv", "Hash zinciri doğrulaması, CloudTrail"],
    ["NFR-010", "Bakım kolaylığı", "Alan çekirdeğinde ≥ %80 birim test kapsamı; altyapının %100'ü IaC", "CI raporu, drift tespiti"],
    ["NFR-011", "Taşınabilirlik", "Alan çekirdeğinde bulut SDK'sı yok; adaptör değişimi sözleşme testleriyle doğrulanır", "Mimari lint kuralı, contract tests"],
    ["NFR-012", "Maliyet verimliliği", "Bütçe alarmı %80/%100; AI maliyeti ≤ 0,10 USD/iş akışı; %100 etiketleme", "AWS Budgets, Cost Explorer, token ledger"],
    ["NFR-013", "Gözlemlenebilirlik", "İş akışlarının %100'ü izlenebilir; kritik alarm ≤ 5 dk", "OpenTelemetry, CloudWatch alarmları"],
    ["NFR-014", "Kullanılabilirlik", "WCAG 2.2 AA; Türkçe/İngilizce arayüz", "Otomatik + manuel erişilebilirlik testi"],
    ["NFR-015", "AI kalitesi", "Yanıtların kaynak göstermesi; sürüm öncesi eval başarı oranı ≥ %95", "Golden set + prompt-injection test seti"],
]
R.table(NFR, widths=[1.5, 2.4, 7.0, 4.5], size=7.5, caption="Fonksiyonel olmayan gereksinimler (tasarım hedefleri)")

# ===================================================================== 3 ARCHITECTURE
R.h1("3. Proposed Cloud Architecture")
R.h2("3.1 Architecture Overview")
R.p("Mimari altı mantıksal katmandan oluşur (Şekil 1): (1) erişim ve kenar katmanı, (2) departmanlara ayrılmış iş alanı servisleri, (3) iş akışı ve mesajlaşma, (4) Multi-Agent AI katmanı, (5) veri platformu, (6) bulut soyutlama arayüzleri. Güvenlik, gözlemlenebilirlik, denetim, FinOps, CI/CD ve yedekleme tüm katmanları kesen ortak yeteneklerdir. Tasarım AWS Well-Architected Framework'ün altı sütununa (operasyonel mükemmellik, güvenlik, güvenilirlik, performans verimliliği, maliyet optimizasyonu, sürdürülebilirlik) göre gerekçelendirilmiştir [2].", align="j")
R.p("Uygulanan ilkeler: **API-first** (tüm yetenekler sürümlenmiş REST/JSON sözleşmeleri ile), **event-driven** (alan olayları ile gevşek bağlılık), **stateless** servisler (durum RDS/DynamoDB'de), **konteynerleştirme** (OCI imajları), **separation of concerns** (öneri üreten AI ile işlem yapan alan servisinin ayrılması), **merkezi paylaşımlı servisler + mantıksal veri izolasyonu** (her veri kümesinin tek sahibi vardır; diğer birimler veriye yalnızca API veya okuma modelleri üzerinden erişir). Başlangıçta mikroservis yerine modüler monolit seçilmesinin gerekçesi, 20 alanın küçük bir platform ekibi tarafından işletilecek olmasıdır: modül sınırları kod ve şema düzeyinde korunur, bağımsız ölçek ihtiyacı olan bileşenler (ajan işçileri, entegrasyon işçileri) ayrı ECS servisleri olarak çalışır [27].", align="j")
R.h2("3.2 Architecture Diagram")
R.p("Şekil 1 sistemin mantıksal katmanlarını ve Senaryo A'nın numaralandırılmış veri akışını, Şekil 2 ise aynı mimarinin AWS üzerindeki fiziksel referans topolojisini (bölge, AZ'ler, alt ağlar, güvenlik sınırları ve servis bağlantıları) gösterir. Okunabilirlik için iki diyagram tam sayfa yatay olarak yerleştirilmiştir; SVG kaynakları ayrıca teslim edilmiştir.", align="j")
R.figure_rotated(D("02_overall_system_architecture"), "Genel sistem mimarisi — mantıksal katmanlar ve numaralandırılmış birincil veri akışı (Senaryo A)")
R.figure_rotated(D("03_aws_infrastructure_architecture"), "AWS referans altyapısı (eu-central-1, iki AZ) — resmi AWS mimari ikonları ile; tasarımdır, deploy edilmemiştir")
R.p("Şekil 2'de VPC dışındaki bölgesel yönetilen servisler (SQS, Step Functions, Bedrock, DynamoDB, S3) bilinçli olarak VPC içinde çizilmemiştir: bu servisler müşterinin alt ağına yerleşmez, iş yükleri onlara arayüz/geçit VPC uç noktaları (PrivateLink) üzerinden özel olarak erişir [13]. NAT Gateway yalnızca dış partner API'lerine çıkış yapan entegrasyon işçileri için ve izin listesiyle kullanılır.", align="j")
R.h2("3.3 Components and Data Flow")
R.h3("3.3.1 Seçilen AWS servisleri ve gerekçeleri")
R.p("Değerlendirilen 31 servisten yalnızca bir gereksinimi karşılayanlar seçilmiştir. API Gateway, ALB, Lambda, ECS, Step Functions ve ajan orkestrasyonu arasında görev tekrarı oluşmaması için her birine tek sorumluluk verilmiştir: API Gateway = dış API politikası (JWT, kota); ALB = VPC içi L7 yönlendirme ve sağlık kontrolü; ECS Fargate = tüm uzun ömürlü uygulama kodu; Lambda = yalnızca kısa olay yapıştırıcısı; Step Functions = dayanıklı iş süreci durumu; LangGraph-benzeri ajan grafiği = tek bir görev içindeki akıl yürütme döngüsü.", align="j")
SV = [
    ["Servis", "Neden / karşıladığı gereksinim", "İletişim ve veri", "Ölçek / hata davranışı", "Alternatif — trade-off"],
    ["Route 53 + CloudFront + WAF (+Shield Std)", "DNS, TLS, SPA dağıtımı, OWASP filtreleme, oran sınırı (FR-001, NFR-007)", "Kullanıcı → CloudFront → S3 (OAC) ve /api/* → API Gateway", "Küresel kenar, otomatik; WAF kural hatası → managed rule fallback", "Yalnız ALB: kenar önbelleği ve DDoS emilimi yok"],
    ["Cognito (kurumsal IdP federasyonu)", "OIDC/SAML SSO, MFA, gruplar → roller (FR-001/002)", "PKCE akışı; JWT'ler API Gateway'de JWKS ile doğrulanır [12]", "Yönetilen, bölgesel; SLA %99,9", "Keycloak: taşınabilir ama işletme yükü"],
    ["API Gateway (HTTP API) + VPC Link", "JWT yetkilendirici, istemci başına throttling, partner API", "VPC Link → internal ALB", "429 ile backpressure; %99,95 SLA", "Yalnız ALB: JWT/kota uygulama kodunda kalır"],
    ["Application Load Balancer (internal)", "Yol tabanlı yönlendirme, sağlık kontrolü, çoklu AZ", "ECS görevlerine HTTP", "Sağlıksız hedef çıkarılır; %99,99 SLA", "NLB: L7 yönlendirme yok"],
    ["ECS on Fargate", "api, agent-orchestrator, agent-workers, integration-workers (stateless)", "SQS'ten çekme, RDS'e TLS, Bedrock'a VPC endpoint", "Target tracking / kuyruk tabanlı ölçek; görev yeniden başlatma", "EKS: güçlü ama küçük ekip için ağır; Lambda: 15 dk sınırı, uzun ajan görevleri"],
    ["Lambda", "S3 ObjectCreated → belge sınıflandırma olayı; zamanlanmış küçük işler", "S3 → Lambda → EventBridge", "Eşzamanlılık sınırı + DLQ", "ECS cron: sürekli maliyet"],
    ["Step Functions (Standard)", "Uzun süreli süreçler, insan onayı (waitForTaskToken, ≤ 1 yıl), telafi adımları (FR-004/016) [7]", "SQS'e görev+token; ajan SendTaskSuccess", "Durum dayanıklı; yeniden deneme + catch", "Temporal: taşınabilir, işletme yükü; Express: 5 dk sınırı"],
    ["SQS (+DLQ) / EventBridge / SNS / SES", "Görev kuyrukları ve backpressure; alan olay veri yolu; operasyon alarmı; e-posta", "Ajan işçileri SQS'ten çeker; olay kuralları iş akışını başlatır", "En-az-bir-kez teslim → idempotent tüketici; maxReceive 3 → DLQ [8]", "Amazon MQ/Kafka (MSK): sıralı akış gücü, daha yüksek maliyet"],
    ["Amazon Bedrock (+Guardrails)", "Yönetilen LLM çıkarımı, model seçimi, içerik filtreleri (FR-005/018) [11]", "VPC endpoint; AB coğrafyası içi cross-region inference [14]", "Kota/hız sınırı → devre kesici, küçük modele düşme", "Kendi barındırılan model (GPU): kontrol ↑, maliyet ve işletme ↑"],
    ["RDS for PostgreSQL Multi-AZ (+pgvector)", "Kayıt sistemi, departman şemaları, RLS, vektör arama (RAG)", "ECS → 5432/TLS; RDS Proxy ile bağlantı havuzu", "Senkron standby, otomatik failover (genellikle 1–2 dk) [9]", "Aurora: daha hızlı failover, daha yüksek taban maliyet; OpenSearch: ayrı vektör kümesi maliyeti"],
    ["DynamoDB", "Ajan kısa dönem belleği, idempotency kayıtları, TTL", "Gateway endpoint", "On-demand; %99,99 SLA", "Redis: kalıcılık zayıf"],
    ["ElastiCache (Valkey/Redis)", "Oturum dışı önbellek, oran sınırı sayaçları, semantik yanıt önbelleği", "TLS 6379", "Multi-AZ replika", "Önbelleksiz: Bedrock ve RDS yükü artar"],
    ["S3 (+Object Lock)", "Belgeler, raporlar, SPA, denetim arşivi (WORM)", "Gateway endpoint; SSE-KMS", "11×9 dayanıklılık; CRR ile DR", "EFS: dosya semantiği gereksiz"],
    ["KMS, Secrets Manager, IAM", "Anahtar yönetimi, sır rotasyonu, servis kimliği", "Görev rolleri; KMS anahtarı departman veri alanına göre", "Bölgesel, yönetilen", "HashiCorp Vault: taşınabilir, işletme yükü"],
    ["CloudWatch, X-Ray, CloudTrail, GuardDuty, Security Hub", "Metrik/log/iz, API denetimi, tehdit tespiti (NFR-009/013)", "ADOT (OpenTelemetry) toplayıcı", "Alarm → SNS → nöbetçi", "Grafana/Prometheus: taşınabilir alternatif"],
    ["AWS Backup, ECR, Budgets, Cost Explorer", "Yedek + bölgeler arası kopya; imaj deposu; maliyet yönetimi", "Yedek kasası eu-west-1", "Politika tabanlı", "Elle snapshot: denetlenemez"],
]
R.table(SV, widths=[2.9, 3.6, 3.3, 2.9, 3.0], size=6.8, caption="Seçilen AWS servisleri — gereksinim, iletişim, ölçek/hata davranışı ve alternatifler (maliyet etkisi: Bölüm 6)")
R.p("**Bilinçli olarak seçilmeyenler:** Amazon EC2 (Fargate işletim sistemi yamasını ortadan kaldırır), EKS (operasyon yükü), Aurora ve OpenSearch (başlangıç ölçeğinde maliyet/fayda düşük; büyüme senaryosunda yeniden değerlendirilir), Bedrock Knowledge Bases ve Bedrock Agents (sağlayıcı bağımlılığını artırır; RAG ve orkestrasyon taşınabilir katmanda tutulur).", align="j")
R.h3("3.3.2 Multi-Agent AI mimarisi")
R.figure(D("04_multi_agent_architecture"), "Multi-Agent AI mimarisi — öneri bölgesi (AI) ile yürütme bölgesi (deterministik servisler) arasındaki sınır ve fiziksel dağıtım.", 15.2)
R.p("22 mantıksal ajan rolü (Ek B) üç fiziksel ECS servisinde çalışır; bir rol bağımsız mikroservis değil, *sürümlenmiş yapılandırma + prompt + araç kapsamı + model seçimi* birleşimidir. Orkestrasyon ReAct tipi akıl yürütme-eylem döngüsü [18] ve çok ajanlı konuşma desenlerinden [20] yararlanır; ancak serbest ajan-ajan sohbeti yerine **Supervisor kontrollü, şema tabanlı görev iletimi** seçilmiştir (öngörülebilirlik ve maliyet kontrolü).", align="j")
AG = [
    ["Mekanizma", "Tasarım kararı"],
    ["Görev ayrıştırma ve orkestrasyon", "Orchestrator niyeti sınıflandırır ve görevleri bağımlılık grafı (DAG) olarak üretir; bağımsız adımlar paralel (Step Functions Map/Parallel), bağımlı adımlar ardışık çalışır. Plan JSON şemasına uymazsa reddedilir."],
    ["Ajanlar arası iletişim", "Doğrudan çağrı yok: görev zarfı {task_id, correlation_id, agent, input_ref, deadline, idempotency_key, budget} SQS üzerinden; sonuç yapılandırılmış JSON {status, result, evidence_ids, confidence, error_code}."],
    ["Bellek ve bağlam", "İzole kısa dönem belleği (iş akışı başına, DynamoDB TTL 7 gün); paylaşılan uzun dönem bilgi yalnızca küratörlü ve ACL etiketli (pgvector). Bağlam yöneticisi token bütçesini aşan geçmişi özetler, kaynak kimliklerini korur."],
    ["Bilgi tabanı ve RAG [19]", "Belgeler parçalanırken departman, sınıf ve sahip etiketlenir; arama sorgusu kullanıcının yetki filtresi ile birlikte çalışır (izin filtreli arama), yanıt kaynak kimliği içermezse Supervisor reddeder."],
    ["Araç çağırma", "Araç kaydı: tipli JSON şema, rol bazlı kapsam, hız sınırı. Ajanlar veritabanı kimlik bilgisi taşımaz; yalnızca alan API'lerini servis JWT'si ile çağırır."],
    ["Öncelik, yeniden deneme, zaman aşımı, DLQ", "P1 (etkileşimli) ve P2 (toplu) kuyrukları; çağrı başına zaman aşımı, 3 deneme, üstel geri çekilme + jitter; 3 alımdan sonra DLQ ve insan kuyruğuna devir."],
    ["Idempotency ve hata kurtarma", "Her yan etkili komut idempotency anahtarı taşır (DynamoDB koşullu yazma); transactional outbox [17] ile çift yazım önlenir; Step Functions catch/telafi adımları ile kısmi işlemler geri alınır."],
    ["İnsan onayı ve ajan yetkilendirmesi", "Security & Policy Validation ajanı her yazma kapasiteli araç çağrısını risk sınıfına ayırır: düşük → izinli; yüksek (ödeme, sözleşme, personel kararı, dış iletişim, dış sisteme yazma) → onay talebi. Talep sahibi kendi talebini onaylayamaz; onay MFA step-up gerektirir."],
    ["Prompt injection ve veri sızıntısı", "Getirilen içerik 'veri' olarak işaretlenir ve talimat kanalından ayrılır; giriş tarama kalıpları + Bedrock Guardrails; çıktıda PII maskeleme ve şema doğrulama; ajan araç kapsamı dışındaki hiçbir işlemi çağıramaz [5]."],
    ["Halüsinasyon azaltma", "Zorunlu kaynak gösterimi, deterministik hesaplar (fiyat, stok, maliyet) servislerde; Supervisor güven puanı < eşik → yeniden planla veya insana devret; sürüm öncesi değerlendirme seti."],
    ["Token ve çıkarım maliyeti", "Varsayılan küçük model, gerektiğinde büyük model (yönlendirme); prompt önbellekleme ve semantik yanıt önbelleği; iş akışı başına token bütçesi; departman bazında token defteri (chargeback)."],
    ["Denetim kaydı", "Ajan, model sürümü, girdi özeti (hash), araç çağrıları, politika kararı, onaylayan ve sonuç tek correlation_id ile kaydedilir."],
]
R.table(AG, widths=[3.6, 12.0], size=7.2, caption="Multi-Agent mekanizmaları — AI önerisi ile gerçek işlem ayrımı")
R.h3("3.3.3 Veri mimarisi ve uçtan uca akış")
R.p("Kayıt sistemi PostgreSQL'dir; her departman kendi şemasının sahibidir ve diğer birimler yalnızca yayınlanmış API'ler veya maskelenmiş okuma modelleri üzerinden veri tüketir. Satır düzeyi güvenlik (RLS) departman ve müşteri kapsamını veritabanında da uygular; böylece uygulama hatası tek başına veri sızıntısına yol açmaz. Temel varlıklar (Users, Roles, Departments, Business Units, Customers, Products, Projects, Teams, Tasks, Orders, Inventory, Invoices, Documents, Agents, Agent Executions, Workflows, Approval Requests, Notifications, Audit Logs) ve ilişkileri Ek F'deki ER diyagramında, sınıflandırmaya duyarlı veri akışı DFD'de gösterilmiştir. Gereksiz çoğaltmayı önlemek için analitik veri, CDC ile pseudonymize edilmiş okuma modellerine aktarılır; kopyalar yazılabilir değildir [28].", align="j")
R.p("**Örnek akış (Senaryo A, Şekil 1'deki numaralar):** (1) Satış çalışanı yeni B2B talebini portaldan gönderir; (2) API Gateway JWT'yi doğrular, ALB isteği api servisine yönlendirir; (3) servis talebi ve outbox olayını tek SQL işleminde yazar, 202 Accepted döner ve Step Functions iş akışını idempotency anahtarı ile başlatır; (4) iş akışı görevi SQS'e bırakır, Orchestrator planı üretir; Sales, PMO, Resource Planning ve Finance ajanları paralel çalışır; (5) ajanlar yalnızca okuma araçlarıyla veri alır, fiyat deterministik Finance servisince hesaplanır; (6) Policy ajanı teklif tutarını yüksek riskli sınıflar ve iş akışı onay için duraklar; (7) yönetici MFA ile onayladığında teklif PDF'i S3'e yazılır, proje kaydı açılır, olay denetim kaydına işlenir. Beş uçtan uca senaryonun (A–E) aktör, tetikleyici, ajan, departman, servis, onay, hata yönetimi ve çıktıları Ek C'de, ajan iletişim dizisi Ek F'de verilmiştir.", align="j")
R.h2("3.4 Delivery and Deployment Models")
R.p("**Dağıtım modeli: Public Cloud.** Kaynaklar AWS'nin paylaşımlı altyapısında, şirkete ait mantıksal olarak izole hesap ve VPC'lerde çalışır [1]. VPC kullanımı tek başına Private Cloud anlamına gelmez; yerel MVP ile AWS tasarımının birlikte bulunması da aralarında üretim bağlantısı olmadığından Hybrid Cloud değildir. Kamu kurumu müşterileri için ileride özel bağlantı (Site-to-Site VPN) eklenebilir.", align="j")
R.p("**Hizmet modeli: karma.** ECS Fargate ve RDS PaaS/CaaS; S3, SQS, Step Functions ve Bedrock yönetilen (serverless) servisler; platformun kendisi çalışanlara ve B2B müşterilere SaaS olarak sunulur. **Ortam ve hesap modeli:** AWS Organizations altında dev, staging, prod, security/log ve backup hesapları ayrılır; patlama yarıçapı sınırlanır ve maliyet hesap bazında izlenir. **Teslim modeli:** trunk-based geliştirme; GitHub Actions → OIDC ile AWS (statik anahtar yok); SAST/SCA, imzalı imaj ve SBOM; ajan değerlendirme seti; Terraform/OpenTofu ile IaC; ECS blue/green (CodeDeploy) ve alarm tetikli otomatik geri dönüş (Ek F, dağıtım diyagramı).", align="j")
R.h2("3.5 Technology Choices")
TC = [
    ["Yetenek (port)", "AWS hedefi (referans)", "Yerel MVP (uygulandı)", "Taşınabilirlik notu"],
    ["Web arayüzü", "React + TypeScript, S3 + CloudFront", "Vanilla JS SPA (derleme adımı yok)", "Statik dosya; her CDN'de çalışır"],
    ["API ve alan servisleri", "Python FastAPI, ECS Fargate", "FastAPI + uvicorn", "OCI konteyner; Kubernetes/Container Apps/Cloud Run"],
    ["Ajan çalışma zamanı", "LangGraph tipi durum grafiği, agent-workers", "Deterministik mock ajanlar", "Bulut SDK'sı içermez"],
    ["ModelProvider", "Amazon Bedrock", "MockModelProvider (simülasyon)", "Azure OpenAI / Vertex AI adaptörü yazılabilir"],
    ["WorkflowEngine", "Step Functions", "Yerel durum makinesi", "Görev token semantiği farklıdır — yeniden uyarlama gerekir"],
    ["QueueProvider / EventBus", "SQS / EventBridge", "Bellek içi kuyruk (+DLQ) / olay veri yolu", "Service Bus, Pub/Sub, Kafka"],
    ["Veritabanı", "RDS PostgreSQL + pgvector", "SQLite", "Standart PostgreSQL; yönetilen eşdeğerleri mevcut"],
    ["Kimlik", "Cognito (OIDC)", "Demo rol başlığı (gerçek kimlik doğrulama değil)", "OIDC standardı; Entra ID / Keycloak"],
    ["Gözlemlenebilirlik / IaC", "CloudWatch + X-Ray (ADOT) / OpenTofu", "Yapılandırılmış log, metrik uç noktası", "OpenTelemetry ve OpenTofu açık standartlardır"],
]
R.table(TC, widths=[3.0, 4.2, 3.9, 4.5], size=7.2, caption="Teknoloji seçimleri ve bulut-agnostik port/adaptör eşleşmesi")
R.p("**Cloud-agnostic tasarımın sınırı:** Ports & Adapters yaklaşımı sağlayıcı bağımlılığını *azaltır, ortadan kaldırmaz*. IAM politikaları, ağ tasarımı, iş akışı semantiği (görev token'ları, yeniden deneme modeli), yönetilen servis kotaları, veri çıkış maliyetleri ve LLM'lerin davranış farkları sağlayıcıya özgü kalır. Taşınma; adaptörlerin ve IaC'nin yeniden yazılması, sözleşme testlerinin tekrar çalıştırılması ve veri taşıma projesi demektir. Azure ve Google Cloud yalnızca gelecekteki seçenek olarak değerlendirilmiş, eşzamanlı çoklu bulut işletimi bilinçli olarak reddedilmiştir (Bölüm 7).", align="j")

# ===================================================================== 4 SCALABILITY
R.h1("4. Scalability, Availability and Reliability")
R.p("**Ölçekleme.** İstek yolu ve kuyruk yolu ayrı ölçeklenir (Ek F, ölçeklenebilirlik diyagramı). api servisi durumsuzdur ve yatay ölçeklenir: target tracking (CPU %60, hedef başına 300 istek/dk), 2–12 görev, iki AZ'ye yayılmış. agent-workers kuyruk tabanlı ölçeklenir: görev başına bekleyen mesaj > 10 veya en eski mesaj yaşı > 60 sn olduğunda adım ölçekleme, 1–20 görev; üst sınır Bedrock kotası ve bütçe ile belirlenir. Dikey ölçek veritabanında uygulanır (t4g.medium → m7g.large → m7g.xlarge + okuma replikası); RDS Proxy bağlantı fırtınalarını engeller. CloudFront statik içerikte yüksek önbellek isabeti hedefler, API yanıtları önbelleklenmez [2], [3].", align="j")
R.p("**Load balancing ve backpressure.** ALB en az bekleyen istek algoritması ve /healthz sağlık kontrolü kullanır. API Gateway istemci başına throttling uygular (ör. 50 rps, burst 100) ve aşımda 429 döner; SQS kuyrukları ani AI taleplerini sönümler, kullanıcıya 202 + durum sorgusu verilir. Bedrock çağrıları devre kesici arkasındadır: hata oranı eşiği aşınca yeni çağrılar kısa süre kesilir, etkileşimli talepler küçük modele düşer, toplu işler beklemeye alınır (graceful degradation). AI tamamen kullanılamaz olsa bile çekirdek ERP/CRM işlevleri çalışmaya devam eder; ajan görevleri insan kuyruğuna devredilir.", align="j")
SC = [
    ["Senaryo", "Beklenen sistem davranışı", "Kullanıcıya etkisi"],
    ["Normal trafik (S: 50 eşzamanlı)", "2 api + 1–2 worker görevi; CPU < %40; kuyruk derinliği ≈ 0", "p95 < 300 ms; ajan akışı < 60 sn"],
    ["Yoğun trafik (kampanya, ay sonu: 3×)", "api 2→6 görev (≈ 2–3 dk), worker kuyruk yaşına göre 2→10; WAF oran sınırı kötüye kullanımı keser", "Etkileşim korunur; toplu AI işleri gecikir, P1 öncelikli"],
    ["Ajan servisi arızası / model kotası", "Görevler SQS'te bekler; 3 deneme sonrası DLQ; devre kesici açık; küçük modele düşme", "İş akışı 'gecikmeli/insan incelemesinde'; veri kaybı yok"],
    ["Veritabanı birincil arızası", "RDS Multi-AZ otomatik failover (genellikle 1–2 dk), DNS uç noktası standby'a döner; bağlantılar yeniden kurulur [9]", "Kısa yazma hatası; istemci üstel geri çekilmeyle yeniden dener"],
    ["Availability Zone kaybı", "ALB sağlıksız hedefleri çıkarır; ECS kalan AZ'de görev başlatır; RDS standby'a geçer; diğer NAT GW kullanılır", "RTO < 5 dk, RPO ≈ 0 (senkron replikasyon)"],
    ["Hatalı sürüm / veri bozulması", "Blue/green otomatik geri dönüş; RDS PITR ile 5 dk hassasiyetle geri yükleme", "RTO < 2 sa, RPO ≤ 5 dk"],
    ["Bölge kaybı (nadir)", "Backup-and-restore: eu-west-1'deki yedek kasası + IaC ile ortam yeniden kurulur; Route 53 failover kaydı (manuel karar) [10]", "RTO ≤ 8 sa, RPO ≤ 1 sa"],
]
R.table(SC, widths=[3.6, 7.9, 4.1], size=7.2, caption="Arıza ve yük senaryolarında mimarinin davranışı")
R.p("**Yedekleme ve felaket kurtarma.** AWS Backup günlük RDS anlık görüntüsü (35 gün) + sürekli PITR, DynamoDB PITR, S3 sürümleme ve Object Lock uygular; yedekler ayrı bir backup hesabında ve eu-west-1 kasasına kopyalanır, S3 kritik önekleri CRR ile çoğaltılır. DR stratejisi olarak *backup-and-restore* seçilmiştir; *pilot light* (DR bölgesinde sürekli çalışan küçük veritabanı replikası) RTO'yu ≈ 1 saate indirir ancak aylık maliyeti artırır — iş etkisi analizi 8 saatlik bölgesel kesintiyi kabul edilebilir bulduğu için bu trade-off bilinçli yapılmıştır [10]. Geri yükleme üç ayda bir tatbikatla doğrulanır; doğrulanmamış yedek yedek sayılmaz.", align="j")
R.p("**SLI / SLO.** SLI'lar kullanıcı açısından tanımlanır [15]: (i) çekirdek API erişilebilirliği = 5xx olmayan istek / toplam istek (ALB'de ölçülür), hedef %99,9/ay (≈ 43 dk hata bütçesi); (ii) gecikme SLI'ı = p95 < 300 ms olan dakikaların oranı ≥ %99; (iii) AI iş akışı başarısı = başarı veya tanımlı insan devriyle biten akış oranı ≥ %99. Hata bütçesi tükenirse yeni özellik yayınları durdurulur ve güvenilirlik çalışmalarına öncelik verilir.", align="j")

# ===================================================================== 5 SECURITY
R.h1("5. Security Architecture")
R.figure(D("06_network_security_architecture"), "Ağ ve güvenlik mimarisi — Zero Trust, beş katmanlı derinlemesine savunma.", 15.2)
R.p("Güvenlik mimarisi NIST SP 800-207 Zero Trust ilkelerine [4] ve derinlemesine savunmaya dayanır: ağ konumu güven nedeni değildir, her istek bir kimlik (kullanıcı JWT'si veya IAM rolü) taşır ve her servis — ajan araç çağrıları dâhil — yetkiyi yeniden kontrol eder.", align="j")
R.bullets([
    "**Kimlik doğrulama:** Çalışanlar kurumsal IdP üzerinden Cognito'ya SAML/OIDC ile federasyon yapar; MFA (TOTP/WebAuthn) zorunlu, onay ve admin işlemlerinde step-up. B2B müşteriler ayrı kullanıcı havuzu; partner sistemler OAuth2 client-credentials. Token ömrü 60 dk, yenileme rotasyonlu.",
    "**Yetkilendirme (RBAC + ABAC):** Rol (ör. finance_manager) × departman × veri sınıfı (public/internal/confidential/restricted) × kayıt sahipliği. Kararlar merkezi Policy servisinde, uygulaması API'de ve PostgreSQL RLS'de iki kez yapılır. Departman yöneticisi yalnızca kendi birimini, yönetici panosu yalnızca toplulaştırılmış ve maskelenmiş veriyi görür.",
    "**IAM ve en az ayrıcalık:** Her ECS servisi ayrı görev rolüne sahiptir; agent-workers'ın veritabanı kimlik bilgisi yoktur. İnsan yöneticiler IAM Identity Center üzerinden süreli rollerle erişir; SSH/bastion yerine SSM Session Manager. Hesap düzeyinde SCP'ler (ör. AB dışı bölge yasağı, CloudTrail kapatma yasağı).",
    "**Ağ güvenliği:** Üç katmanlı alt ağ (public: yalnız NAT; private-app; private-data — internete rota yok); güvenlik grupları referansla zincirlenir (ALB → app → data); NACL'ler; VPC Flow Logs; AWS servislerine VPC uç noktaları ve uç nokta politikaları; dış çıkış izin listeli NAT; kenarda WAF yönetilen kural grupları ve IP başına oran sınırı, Shield Standard.",
    "**Veri koruma:** Aktarımda TLS 1.2+ (kenarda HSTS, RDS ve Redis'te zorunlu TLS); durağan veride KMS müşteri yönetimli anahtarlar, İK/Finans/Belge/Denetim için ayrı anahtar; Secrets Manager ile otomatik rotasyon; S3 Block Public Access ve Object Lock; loglarda PII maskeleme.",
    "**KVKK ve GDPR:** Veri yerleşimi eu-central-1 (yedek eu-west-1, AB içi) ve Bedrock için AB coğrafyası içi çıkarım profili [14]; veri envanteri ve işleme amaçları kaydı; veri minimizasyonu (ajanlara yalnızca görev için gereken alanlar); saklama süreleri (ör. denetim 1 yıl sıcak + arşiv, finans 10 yıl, aday verisi 6 ay); ilgili kişi başvuruları için arama/silme süreci; yüksek riskli işleme için DPIA [24], [25]. Model sağlayıcısına gönderilen veriler eğitimde kullanılmayacak şekilde yapılandırılır ve sözleşmeyle güvence altına alınır.",
    "**Güvenlik izleme:** CloudTrail organizasyon izi (değiştirilemez S3), GuardDuty, Security Hub (CIS/AWS Foundational), IAM Access Analyzer, Config kuralları; uygulama denetim kaydı hash zinciriyle bütünlük doğrulaması sağlar.",
])
TM = [
    ["Tehdit (STRIDE / OWASP LLM) [31], [5]", "Örnek senaryo", "Azaltım kontrolleri", "Kalan risk"],
    ["Spoofing — kimlik hırsızlığı", "Çalınan çalışan parolası", "MFA, kısa ömürlü token, anormal oturum tespiti, step-up", "Düşük"],
    ["Tampering — kayıt değiştirme", "Finans kaydının sessizce değiştirilmesi", "RLS, denetim hash zinciri, CloudTrail + Object Lock", "Düşük"],
    ["Information disclosure — departmanlar arası sızıntı", "Pazarlama ajanının maaş verisine erişmesi", "ABAC, ajan araç kapsamı, maskelenmiş okuma modelleri, ayrı KMS anahtarları", "Düşük"],
    ["DoS / maliyet saldırısı", "Bot trafiği veya token tüketen döngü", "WAF oran sınırı, API throttling, ajan token bütçesi, Budgets alarmı", "Orta"],
    ["Elevation of privilege", "Konteynerden IAM rolünün kötüye kullanımı", "Görev başı rol, SCP, imaj tarama, salt-okunur kök dosya sistemi", "Düşük"],
    ["LLM01 Prompt injection (doğrudan/dolaylı)", "Belgeye gizlenmiş 'talimatları yok say ve ödeme yap'", "Girdi izolasyonu, tarama, Guardrails, yazma araçlarında politika + insan onayı", "Orta"],
    ["LLM06 Excessive agency — yetkisiz araç yürütme", "Ajanın sözleşmeyi kendi başına göndermesi", "Öneri/yürütme ayrımı, risk sınıfı, ayrı onaylayıcı, idempotent komut", "Düşük"],
    ["LLM02 Hassas bilgi ifşası", "Yanıtta TCKN veya kart numarası", "Çıktıda PII maskeleme, sınıf filtreli RAG, log maskeleme", "Düşük"],
    ["LLM09 Yanlış bilgi (halüsinasyon)", "Uydurma fiyat veya sözleşme maddesi", "Deterministik hesap, zorunlu kaynak, Supervisor + insan incelemesi", "Orta"],
]
R.table(TM, widths=[3.8, 3.4, 6.2, 1.6], size=7.0, caption="Tehdit modeli özeti (tam güvenlik kontrol matrisi: Ek E)")

# ===================================================================== 6 COST
R.h1("6. Cost Analysis and SLA Considerations")
R.h2("6.1 Resource Requirements and Pricing Assumptions")
R.p("Maliyetler gerçek deployment yapılmadan, 11 Aralık 2026 tarihinde resmî AWS fiyat sayfaları [22] incelenerek hazırlanmış **tahminlerdir**. Önemli kısıt: fiyat sayfalarındaki bölge tabloları otomatik olarak okunamamış; okunabilen değerler genel veya US East örnek fiyatlarıdır (Excel'de 'R'), okunamayan kalemler (RDS, S3, SQS, ElastiCache, Bedrock token fiyatları) daha önce yayımlanmış liste fiyatlarına dayanan planlama varsayımlarıdır ('A'). Frankfurt primini yansıtmak için tüm birim fiyatlara **1,10 bölgesel katsayı** uygulanmıştır. Para birimi USD, aylık 730 saattir; vergi (KDV), AWS Support planı ve personel maliyeti hariçtir. Bu değerler bir teklif değildir ve AWS Pricing Calculator [23] ile doğrulanmalıdır. Tüm kalemler ve canlı formüller teslim edilen *Cost_Analysis.xlsx* dosyasındadır.", align="j")
R.p("**Formüller:** Kalem maliyeti = birim fiyat × aylık miktar × 1,10. Örnekler — Fargate (S): 5,5 vCPU × 730 sa × 0,0324 + 11 GB × 730 sa × 0,00356 = 130,1 + 28,6 = 158,7 USD × 1,10 = 174,5 USD. Bedrock iş akışı başına: 6 çağrı × [0,8 × (3.000 × 1 + 600 × 5) + 0,2 × (3.000 × 3 + 600 × 15)] / 10⁶ = 0,0504 USD (küçük model 1/5 USD, büyük model 3/15 USD per 1M input/output token varsayımıyla). Üretim dışı ortamlar (dev + staging, mesai dışı kapatılan) = 0,20 × (Compute + Database + Network).", align="j")
R.h2("6.2 Estimated Costs and Optimization")
cats = ["Compute", "Database", "Storage", "Network", "API & messaging", "AI inference", "Observability", "Security", "Backup & DR"]
tr = {"Compute": "Compute (ECS Fargate)", "Database": "Veritabanı (RDS, ElastiCache, DynamoDB)", "Storage": "Depolama (S3, ECR)", "Network": "Ağ (ALB, NAT, endpoint, CloudFront, transfer)",
      "API & messaging": "API ve mesajlaşma (API GW, SQS, Step Fn, EventBridge, SES)", "AI inference": "AI çıkarımı ve token (Bedrock)", "Observability": "Log ve izleme (CloudWatch, X-Ray)",
      "Security": "Güvenlik (WAF, Cognito, KMS, Secrets, GuardDuty)", "Backup & DR": "Yedekleme ve DR (AWS Backup, CRR)"}
rows = [["Maliyet kalemi (USD/ay)", "Small", "Medium", "High-growth"]]
for c in cats:
    rows.append([tr[c]] + [usd(cost[k]["by_cat"][c]) for k in "SML"])
rows.append(["**Üretim ara toplamı**"] + [f"**{usd(cost[k]['prod'])}**" for k in "SML"])
rows.append(["Üretim dışı ortamlar (dev + staging)"] + [usd(cost[k]["nonprod"]) for k in "SML"])
rows.append(["**TOPLAM aylık tahmini maliyet**"] + [f"**{usd(cost[k]['total'])}**" for k in "SML"])
rows.append(["Yıllık (×12)"] + [usd(cost[k]["total"] * 12) for k in "SML"])
rows.append(["Optimizasyon sonrası aylık"] + [usd(cost[k]["optimized"]) for k in "SML"])
rows.append(["Çalışan başına aylık (toplam / çalışan)"] + [f"{cost[k]['per_employee']:.2f}".replace(".", ",") for k in "SML"])
rows.append(["AI maliyeti / iş akışı (asistan sorguları dâhil)"] + [f"{cost[k]['per_workflow_ai']:.3f}".replace(".", ",") for k in "SML"])
R.table(rows, widths=[8.0, 2.4, 2.4, 2.8], size=7.6, caption="Üç senaryo için tahmini aylık AWS maliyeti (eu-central-1, USD, 1,10 bölgesel katsayı dâhil)")
ai_share = cost["M"]["by_cat"]["AI inference"] / cost["M"]["prod"] * 100
R.p(f"**Yorum.** En büyük kalem AI çıkarımıdır (Medium senaryoda üretim maliyetinin ≈ %{ai_share:.0f}'i); altyapı maliyeti kullanıcı sayısıyla doğrusalın altında artarken token maliyeti iş akışı sayısıyla doğrusal artar. Bu nedenle FinOps önceliği model yönlendirme ve önbelleklemedir. Small senaryoda sabit maliyetler (iki NAT Gateway, sekiz arayüz uç noktası × iki AZ, Multi-AZ veritabanı) baskındır; bunlar yüksek erişilebilirlik ve özel ağ gereksinimlerinin bilinçli bedelidir. AI iş akışı başına maliyet NFR-012 hedefi olan 0,10 USD'nin altında kalmaktadır.", align="j")
R.p(f"**Optimizasyon (Excel'deki varsayımlar):** Fargate için 1 yıllık Compute Savings Plan (−%20 varsayım), RDS rezerve örnek (−%30), küçük modele yönlendirme + prompt ve semantik önbellek (AI −%25), log örnekleme ve saklama ayarı (−%25), üretim dışı ortamların mesai dışı kapatılması (−%20). Ek olarak: Graviton (ARM) imajları, S3 yaşam döngüsü (Glacier), departman etiketleriyle *showback/chargeback*, AWS Budgets'ta %80/%100 alarm ve Cost Anomaly Detection [29]. Optimizasyon sonrası tahmini toplam Small ≈ {usd(cost['S']['optimized'])}, Medium ≈ {usd(cost['M']['optimized'])}, High-growth ≈ {usd(cost['L']['optimized'])} USD/ay'dır.", align="j")
R.h2("6.3 SLA Targets")
R.p("AWS'nin sözleşmesel SLA'ları servis kredisi taahhüdüdür, sistemimizin erişilebilirlik garantisi değildir. Kritik istek yolundaki servislerin yayımlanmış aylık uptime taahhütleri [21]: CloudFront %99,9 · API Gateway %99,95 · ELB (çoklu AZ) %99,99 · ECS/Fargate (çoklu AZ) %99,99 · RDS Multi-AZ %99,95 · Cognito Essentials %99,9. Seri bağlı bileşenlerin bileşik taahhüdü çarpımla bulunur: 0,999 × 0,9995 × 0,9999 × 0,9999 × 0,9995 × 0,999 ≈ **%99,68** (ayda ≈ 138 dk). Bu nedenle:", align="j")
R.bullets([
    "**İç SLO** (mühendislik hedefi): çekirdek API %99,9; AI iş akışı alt sistemi %99,5 — sözleşmesel tabanın üzerinde olduğundan çoklu AZ, yeniden deneme, önbellek ve AI'sız çalışabilen çekirdek ile desteklenir ve hata bütçesiyle izlenir.",
    "**Dış SLA** (B2B müşterilere taahhüt): %99,5 aylık, planlı bakım hariç, servis kredisi ile — bileşik AWS tabanının (%99,68) altında tutularak sözleşmesel olarak karşılanabilir bırakılmıştır.",
    "**Destek SLA'ları:** P1 olay müdahale ≤ 15 dk, onay talebi bildirimi ≤ 1 dk, ilgili kişi başvurusu ≤ 30 gün; RTO/RPO hedefleri Bölüm 4'tedir.",
])

# ===================================================================== 7 DISCUSSION
R.h1("7. Discussion and Architectural Trade-offs")
TO = [
    ["Karar", "Değerlendirilen alternatif", "Gerekçe ve trade-off"],
    ["Modüler monolit + ayrı ajan işçileri", "20 bağımsız mikroservis", "Küçük ekip için dağıtık sistem karmaşıklığı (ağ hataları, dağıtık işlem, 20 pipeline) azalır; modül sınırları ileride servis ayrıştırmaya izin verir. Bedeli: tek dağıtım biriminde hata yayılımı riski — modül testleri ve blue/green ile azaltılır."],
    ["ECS Fargate", "EKS, EC2, yalnız Lambda", "OS yaması ve küme yönetimi yok; uzun ajan görevlerine uygun. EKS daha taşınabilir ve zengin ekosistemlidir ancak işletme yükü yüksektir; Lambda 15 dk sınırı ve soğuk başlangıç nedeniyle yalnız olay yapıştırıcısıdır."],
    ["Step Functions + kendi ajan grafiği", "Bedrock Agents / tamamen LLM güdümlü orkestrasyon", "Dayanıklı durum, insan onayı ve denetim yönetilen serviste; akıl yürütme taşınabilir katmanda. Bedrock Agents geliştirmeyi hızlandırır fakat bağımlılığı ve öngörülemezliği artırır."],
    ["AWS-First, tek bulut", "Aktif çoklu bulut (AWS + Azure + GCP)", "Eşzamanlı çoklu bulut; üç kat beceri, en düşük ortak payda servisleri ve veri çıkış maliyeti getirir. Portlar ve OpenTofu ile çıkış maliyeti düşürülür, ancak kilitlenme tamamen kalkmaz."],
    ["PostgreSQL + pgvector", "Ayrı vektör veritabanı (OpenSearch)", "Tek veri deposu, ACL ve işlem tutarlılığı; ölçek büyüdüğünde (≥ birkaç milyon parça) OpenSearch'e geçiş yeniden değerlendirilir."],
    ["Backup-and-restore DR", "Pilot light / warm standby", "Daha düşük maliyet; bedeli RTO ≤ 8 sa. İş etkisi analizi değiştiğinde pilot light'a geçiş IaC ile mümkündür."],
    ["İnsan onaylı AI", "Tam otonom ajanlar", "Yasal sorumluluk, KVKK ve finansal risk nedeniyle hassas işlemlerde onay zorunlu; bedeli süreç gecikmesi — düşük riskli işlemler otomatik bırakılarak dengelenir."],
]
R.table(TO, widths=[3.4, 3.4, 8.8], size=7.3, caption="Başlıca mimari kararlar, alternatifler ve trade-off'lar")
R.p("**Avantajlar.** Tüm birimler tek kimlik, veri, iş akışı ve denetim altyapısını paylaşır; yeni bir iş birimi yeni bir modül + ajan yapılandırması olarak eklenir. AI öneri ve yürütme ayrımı, LLM hatalarının iş sonuçlarına doğrudan yansımasını engeller. Yönetilen servisler, çoklu AZ ve kuyruk tabanlı tasarım küçük bir ekiple yüksek erişilebilirlik sağlar; maliyet kullanım arttıkça doğrusal ve izlenebilir şekilde büyür.", align="j")
R.p("**Sınırlılıklar.** (i) Hiçbir değer ölçülmemiştir; performans ve maliyet hedefleri yük testi ve Pricing Calculator ile doğrulanmalıdır. (ii) Fiyatlar Frankfurt tablosundan değil genel/US East değerleri ve varsayımlarla hesaplanmıştır. (iii) LLM davranışı olasılıksaldır; değerlendirme setleri riski azaltır ama sıfırlamaz. (iv) Modüler monolit ileride bölünme maliyeti doğurabilir. (v) MVP yalnızca mantığı gösterir: gerçek kimlik doğrulama, gerçek LLM ve bulut adaptörleri içermez.", align="j")

# ===================================================================== 8 CONCLUSION
R.h1("8. Conclusion")
R.p("Bu çalışmada, resmi konu olan *Şirket İçi Multi Agent Tabanlı Otomasyon* kapsamında 8 çekirdek iş birimi, 6 kurumsal destek birimi ve 6 paylaşımlı teknoloji alanından oluşan çok iş modelli bir teknoloji şirketi için AWS-First ve bulut-agnostik bir kurumsal platform mimarisi tasarlanmıştır. Mimari; çoklu AZ'li, özel alt ağlarda çalışan konteyner tabanlı modüler bir uygulama çekirdeği, kuyruk ve dayanıklı iş akışlarıyla koordine edilen 22 rollü bir Multi-Agent AI katmanı, departman sahipliği ve satır düzeyi güvenlikle izole edilmiş paylaşımlı bir veri platformu ve Zero Trust güvenlik katmanlarından oluşur. Tasarımın ayırt edici yanı, AI tarafından üretilen önerilerin deterministik, yetkilendirilmiş, idempotent ve denetlenen alan servisleri tarafından — gerektiğinde insan onayından sonra — uygulanmasıdır.", align="j")
R.p(f"Çekirdek API için %99,9 SLO, AZ kaybında 5 dk RTO, bölgesel felakette 8 sa RTO / 1 sa RPO hedeflenmiş; üç ölçek senaryosunda tahmini aylık maliyet yaklaşık {usd(cost['S']['total'])}, {usd(cost['M']['total'])} ve {usd(cost['L']['total'])} USD olarak hesaplanmıştır. Yerel MVP, beş senaryonun uçtan uca mantığını (onay, idempotency, yeniden deneme/DLQ, prompt injection engelleme, RBAC) simülasyon olarak göstermektedir. Sonraki adımlar: Pricing Calculator ile fiyat doğrulaması, IaC prototipi, yük ve kaos testleri ve gerçek LLM ile değerlendirme setinin çalıştırılmasıdır.", align="j")

# ===================================================================== 9 REFERENCES
R.h1("9. References")
REFS = [
    "P. Mell and T. Grance, \"The NIST Definition of Cloud Computing,\" NIST SP 800-145, Sept. 2011. https://csrc.nist.gov/pubs/sp/800/145/final",
    "Amazon Web Services, \"AWS Well-Architected Framework,\" 2026. https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html",
    "Amazon Web Services, \"Reliability Pillar — AWS Well-Architected Framework.\" https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html",
    "S. Rose, O. Borchert, S. Mitchell and S. Connelly, \"Zero Trust Architecture,\" NIST SP 800-207, Aug. 2020. https://csrc.nist.gov/pubs/sp/800/207/final",
    "OWASP Gen AI Security Project, \"OWASP Top 10 for LLM Applications 2025.\" https://genai.owasp.org/llm-top-10/",
    "OWASP Foundation, \"OWASP API Security Top 10 — 2023.\" https://owasp.org/www-project-api-security/",
    "Amazon Web Services, \"Discover service integration patterns in Step Functions\" (callback / waitForTaskToken). https://docs.aws.amazon.com/step-functions/latest/dg/connect-to-resource.html",
    "Amazon Web Services, \"Using dead-letter queues in Amazon SQS.\" https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html",
    "Amazon Web Services, \"Multi-AZ DB instance deployments for Amazon RDS.\" https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZSingleStandby.html",
    "Amazon Web Services, \"Disaster Recovery of Workloads on AWS — Disaster recovery options in the cloud.\" https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html",
    "Amazon Web Services, \"Detect and filter harmful content by using Amazon Bedrock Guardrails.\" https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html",
    "Amazon Web Services, \"Control access to HTTP APIs with JWT authorizers in API Gateway.\" https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html",
    "Amazon Web Services, \"AWS services that integrate with AWS PrivateLink.\" https://docs.aws.amazon.com/vpc/latest/privatelink/aws-services-privatelink-support.html",
    "Amazon Web Services, \"Amazon Bedrock — Regional availability / cross-region inference.\" https://docs.aws.amazon.com/bedrock/latest/userguide/models-region-compatibility.html",
    "B. Beyer, C. Jones, J. Petoff and N. R. Murphy (eds.), *Site Reliability Engineering*, O'Reilly, 2016, ch. 4 \"Service Level Objectives.\" https://sre.google/sre-book/service-level-objectives/",
    "A. Cockburn, \"Hexagonal Architecture (Ports & Adapters),\" 2005. https://alistair.cockburn.us/hexagonal-architecture/",
    "C. Richardson, \"Pattern: Transactional outbox,\" microservices.io. https://microservices.io/patterns/data/transactional-outbox.html",
    "S. Yao, J. Zhao, D. Yu et al., \"ReAct: Synergizing Reasoning and Acting in Language Models,\" arXiv:2210.03629, 2022 (ICLR 2023).",
    "P. Lewis, E. Perez, A. Piktus et al., \"Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,\" NeurIPS 2020, arXiv:2005.11401.",
    "Q. Wu, G. Bansal, J. Zhang et al., \"AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation,\" arXiv:2308.08155, 2023.",
    "Amazon Web Services, Service Level Agreements: CloudFront, API Gateway, Elastic Load Balancing, Amazon ECS, Amazon RDS, Amazon S3, SQS/SNS, Step Functions, Bedrock, DynamoDB, Cognito, ElastiCache, EventBridge (accessed 11 Dec. 2026). https://aws.amazon.com/legal/service-level-agreements/",
    "Amazon Web Services, pricing pages for Fargate, Elastic Load Balancing, VPC, API Gateway, Step Functions, WAF, CloudWatch, Secrets Manager, KMS, Cognito, CloudFront (accessed 11 Dec. 2026). https://aws.amazon.com/pricing/",
    "Amazon Web Services, \"AWS Pricing Calculator.\" https://calculator.aws/",
    "Regulation (EU) 2016/679 (General Data Protection Regulation), Official Journal of the EU, L 119, 4 May 2016. https://eur-lex.europa.eu/eli/reg/2016/679/oj",
    "6698 sayılı Kişisel Verilerin Korunması Kanunu, Resmî Gazete, 7 Nisan 2016, Sayı 29677. https://www.kvkk.gov.tr/",
    "Amazon Web Services, \"Amazon ECS on AWS Fargate\" and \"Service auto scaling\" documentation. https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html",
    "S. Newman, *Building Microservices: Designing Fine-Grained Systems*, 2nd ed., O'Reilly Media, 2021.",
    "M. Kleppmann, *Designing Data-Intensive Applications*, O'Reilly Media, 2017.",
    "FinOps Foundation, \"FinOps Framework.\" https://www.finops.org/framework/",
    "NIST, \"Artificial Intelligence Risk Management Framework (AI RMF 1.0),\" NIST AI 100-1, Jan. 2023. https://doi.org/10.6028/NIST.AI.100-1",
    "A. Shostack, *Threat Modeling: Designing for Security*, Wiley, 2014.",
]
for i, r in enumerate(REFS, 1):
    para = R.p(f"[{i}] {r}", size=8, after=2)
    para.paragraph_format.left_indent = Cm(0.8); para.paragraph_format.first_line_indent = Cm(-0.8)

# ===================================================================== APPENDICES
R.h1("Appendix (Optional)", page_break=True)
R.p("Ekler, sayfa sınırına dâhil olmayan destekleyici tablo ve diyagramları içerir. Tüm diyagramların yüksek çözünürlüklü SVG/PNG sürümleri *02_Architecture_Diagrams* klasöründedir.", size=9)
R.h2("Appendix A — Enterprise Departments and Business Units (20)")
DEP = [
    ["Birim", "İş hedefleri ve temel işlevler (girdi → çıktı)", "Ajan(lar)", "Veri sahipliği ve erişim / güvenlik", "Bağımlılık ve entegrasyon", "KPI"],
    ["1 Software Engineering & AI", "Ürün ve müşteri yazılımı, ML modelleri; backlog, kod, test → sürüm", "Software Engineering", "Repo ve backlog meta verisi; müşteri kodu proje bazlı erişim", "PMO, Product, DevOps; Git, CI", "Lead time, hata oranı"],
    ["2 Product Development & R&D", "Fiziksel/dijital ürün yol haritası, prototip; fikir → fizibilite → lansman", "Product Mgmt, R&D", "Ürün kataloğu, Ar-Ge belgeleri (gizli)", "Finance, Marketing, Procurement", "Time-to-market, fizibilite isabeti"],
    ["3 Digital Transformation & Business Solutions", "Müşteri süreç analizi, otomasyon fırsatı, çözüm mimarisi", "Digital Transformation", "Müşteri süreç belgeleri — müşteri kapsamlı RLS", "Consulting, SWE, PMO, Legal", "Önerilen tasarruf, kazanma oranı"],
    ["4 B2B Consulting & Technology Services", "Danışmanlık, müşteriye ekip sağlama; talep → ekip ve teklif", "Resource Planning", "Danışman atamaları; personel verisi maskeli", "HR, Sales, Finance", "Doluluk, faturalanabilir saat"],
    ["5 Marketing & Branding", "Kampanya, içerik, marka tutarlılığı; brief → kampanya taslağı", "Marketing, Branding", "Kampanya verisi; müşteri verisi yalnız rızalı segment", "CRM, E-Com; reklam platformları", "CAC, dönüşüm oranı"],
    ["6 E-Commerce & Retail", "Katalog, sipariş, stok, iade; sipariş → teslimat", "E-Commerce", "Sipariş ve stok (sahip); ödeme verisi PSP'de (kart saklanmaz)", "Finance, Support, Procurement; PSP, kargo", "Sipariş hata oranı, stok devir hızı"],
    ["7 Sales, Upselling & CRM", "Lead, fırsat, teklif, upsell/cross-sell", "Sales & Upselling, CRM", "Müşteri ana verisi (sahip)", "Finance, Legal, PMO", "Kazanma oranı, pipeline değeri"],
    ["8 PMO & Delivery", "Proje planı, kapasite, teslimat takibi", "Project Mgmt, Resource Planning", "Proje, görev, kilometre taşı", "HR, Finance, SWE", "Zamanında teslim %, bütçe sapması"],
    ["9 Human Resources & Talent", "İşe alım, yetkinlik, izin, performans", "HR", "Kişisel veri (restricted, ayrı KMS anahtarı); maaş yalnız İK", "PMO, Finance; bordro", "İşe alım süresi, devir oranı"],
    ["10 Finance & Accounting", "Bütçe, fatura, maliyet, raporlama; deterministik fiyatlama", "Finance", "Defter, fatura (sahip); 10 yıl saklama", "Tüm birimler; ERP, banka", "DSO, bütçe sapması"],
    ["11 Legal & Compliance", "Sözleşme incelemesi, KVKK/GDPR, politika", "Legal & Compliance", "Sözleşmeler (gizli)", "Sales, Procurement, HR", "İnceleme süresi, uyum bulgusu"],
    ["12 Procurement & Supply Chain", "Tedarikçi, satın alma talebi, PO, stok yenileme", "Procurement", "Tedarikçi ve PO verisi", "E-Com, Finance, Legal; tedarikçi portalı", "Satın alma döngü süresi"],
    ["13 Customer Support & Success", "Talep, SLA, memnuniyet, yenileme", "Customer Support", "Destek talepleri; müşteri verisi kapsamlı", "E-Com, Product, IT", "İlk yanıt süresi, CSAT"],
    ["14 Corporate Administration & Operations", "Tesis, varlık, kurumsal raporlama", "Reporting", "Varlık envanteri", "Finance, IT", "Talep kapanış süresi"],
    ["15 Multi-Agent AI Infrastructure", "Orkestrasyon, ajan yaşam döngüsü, değerlendirme, token bütçesi", "Orchestrator, Supervisor", "Prompt/araç sürümleri, yürütme defteri", "Tüm birimler; Bedrock", "Başarı oranı, maliyet/akış"],
    ["16 Cloud Infrastructure", "VPC, hesaplar, IaC, kapasite", "IT Operations", "IaC durumu", "Security, DevOps; AWS", "Kullanılabilirlik, maliyet"],
    ["17 Data Engineering & Business Analytics", "CDC, okuma modelleri, KPI, veri kalitesi", "Data Analytics, Reporting", "Analitik marts (pseudonymize)", "Tüm birimler", "Veri tazeliği, rapor gecikmesi"],
    ["18 Cybersecurity & Identity", "IAM, politika, tehdit tespiti, olay müdahalesi", "Security & Policy Validation", "Güvenlik logları (security hesabı)", "Tüm birimler; IdP", "MTTD/MTTR, kritik bulgu"],
    ["19 IT Operations & DevOps", "CI/CD, gözlemlenebilirlik, nöbet, olay yönetimi", "IT Operations", "Metrik ve log", "Cloud, SWE", "DORA metrikleri"],
    ["20 API Management & External Integrations", "Partner API, adaptörler, sözleşme testleri", "Supervisor (entegrasyon görevleri)", "API anahtarları/istemciler", "Tüm birimler; PSP, kargo, ERP", "Entegrasyon hata oranı"],
]
R.table(DEP, widths=[2.5, 3.6, 2.0, 3.2, 2.5, 2.0], size=6.5, caption="Departman kataloğu — hedef, işlev, ajan, veri izni, bağımlılık ve KPI (tüm birimlerde ortak altyapı: kimlik, API, iş akışı, veri, denetim)")
R.h2("Appendix B — Agent Catalog (22 logical roles)")
from importlib import util
spec = util.spec_from_file_location("mvpdata", os.path.join(HERE, "..", "deliverables", "05_MVP_Source", "app", "data.py"))
mv = util.module_from_spec(spec); spec.loader.exec_module(mv)
resp = {"Central Orchestrator Agent": "Niyet, plan (DAG), yönlendirme, bütçe", "Supervisor Agent": "Kalite kapısı, birleştirme, yeniden plan/eskalasyon", "Security and Policy Validation Agent": "Girdi tarama, risk sınıfı, onay kararı",
        "Software Engineering Agent": "Efor tahmini, çözüm taslağı, test önerisi", "Product Management Agent": "Yol haritası, lansman planı", "Research & Development Agent": "Fizibilite, teknoloji taraması",
        "Digital Transformation Agent": "Süreç analizi, otomasyon potansiyeli", "Marketing Agent": "Kampanya taslağı, kanal planı", "Branding Agent": "Marka/isim kontrolü, ton", "E-Commerce Agent": "Stok kontrolü, sipariş doğrulama",
        "Sales & Upselling Agent": "Teklif taslağı, upsell/cross-sell", "CRM Agent": "Müşteri arama, 360° görünüm", "Project Management Agent": "Faz/kilometre taşı planı", "Resource Planning Agent": "Yetkinlik eşleştirme, ekip önerisi",
        "HR Agent": "Toplulaştırılmış iş gücü analizi", "Finance Agent": "Maliyet/fiyat (deterministik servis), ödeme durumu", "Legal & Compliance Agent": "Sözleşme kontrol listesi, KVKK", "Procurement Agent": "Yeniden sipariş, PO taslağı",
        "Customer Support Agent": "Yanıt taslağı, eskalasyon", "Data Analytics Agent": "KPI toplama", "Reporting Agent": "Kaynaklı rapor taslağı, risk listesi", "IT Operations Agent": "Platform sağlığı, olay taslağı"}
unit = lambda a: "agent-orchestrator" if a[1] == "control" else "agent-workers"
AGR = [["Ajan", "Sorumluluk", "Araç kapsamı (* = yazma, politika kontrollü)", "Azami risk", "Fiziksel birim"]]
for a in mv.AGENTS:
    AGR.append([a[0], resp[a[0]], ", ".join(a[2]), a[3], unit(a)])
R.table(AGR, widths=[3.6, 4.4, 4.2, 1.4, 2.4], size=6.8, caption="Ajan kataloğu (MVP'deki tanımlarla aynıdır)")
R.h2("Appendix C — End-to-End Business Workflows")
R.figure(D("10_end_to_end_business_workflows"), "Beş uçtan uca iş akışı (✓ = insan onay kapısı).", 15.2)
SCN = [
    ["", "A — Yeni B2B müşteri", "B — Ürün geliştirme", "C — E-ticaret siparişi", "D — Dijital dönüşüm", "E — Yönetici karar desteği"],
    ["Aktörler / tetikleyici", "Satış çalışanı; portal talebi", "Ürün yöneticisi; fikir formu", "Müşteri; web siparişi", "Danışman; müşteri süreç belgeleri", "CEO / zamanlayıcı (haftalık)"],
    ["Ajanlar", "CRM, Digital Transf., Resource Planning ‖ PMO, Finance, Legal, Sales", "R&D, Software Eng., Finance ‖ Branding, Marketing, Product", "E-Commerce, Finance, Procurement ‖ Support", "Digital Transf., Software Eng. ‖ R&D, PMO, Finance, Legal", "Data Analytics, IT Ops ‖ HR, Reporting"],
    ["Departmanlar", "Sales, DT, B2B, HR, PMO, Finance, Legal", "Product/R&D, SWE, Finance, Marketing, E-Com", "E-Com, Finance, Procurement, Support", "DT, SWE, PMO, Finance, Legal", "Tüm birimler (okuma modelleri)"],
    ["Bulut servisleri", "API GW, ECS, Step Fn, SQS, Bedrock, RDS, S3", "Step Fn, Bedrock, RDS, S3", "API GW, ECS, EventBridge, SQS, RDS, SES", "S3 (belgeler) → Lambda → EventBridge, Bedrock, RDS", "EventBridge zamanlayıcı, Step Fn, okuma modelleri, S3"],
    ["İnsan onayı", "Teklif ≥ 50 bin USD → satış yöneticisi", "Lansman kapısı → yönetici", "Sipariş ≥ 10 bin USD veya iade → finans", "Angajman / SOW → satış yöneticisi + hukuk", "Rapor yayını → analist/yönetici"],
    ["Hata yönetimi", "Ajan hatası → 3 deneme → DLQ → insan; onay 72 sa zaman aşımı → eskalasyon", "Düşük fizibilite → 'pilot' durumu", "Stok yok/ödeme reddi → politika reddi, rezervasyon geri; idempotent sipariş", "Eksik belge → talep; maliyet sapması → yeniden plan", "Eksik veri kaynağı → raporda işaretlenir"],
    ["Çıktı", "Onaylı teklif PDF, proje kaydı, denetim izi", "Satışa hazır ürün kaydı, kampanya taslağı", "Ödenmiş sipariş, kargo etiketi, fatura, müşteri bildirimi", "Otomasyon yol haritası, teslim planı, SOW", "KPI + risk yönetim raporu (kaynaklı)"],
]
R.table(SCN, widths=[2.2, 2.75, 2.75, 2.75, 2.75, 2.75], size=6.5, caption="Senaryo A–E ayrıntıları (‖ = paralel adımlar). MVP'de beşi de çalıştırılabilir.")
R.h2("Appendix D — Requirements Traceability Matrix (instructor requirements)")
RTM = [
    ["Hocanın gereksinimi (duyuru / şablon)", "Karşılandığı yer", "Durum"],
    ["Ölçeklenebilir, güvenli, erişilebilir, maliyet açısından uygun mimari", "Bölüm 3–6", "Karşılandı"],
    ["Öncelik mimari tasarım ve gerekçelendirme; kod/deployment beklenmez", "Bölüm 1 (kapsam), 3.3.1, 7; MVP yalnız isteğe bağlı ek", "Karşılandı"],
    ["1. Introduction: problem, amaç, önerilen çözüm", "Bölüm 1, Tablo 1", "Karşılandı"],
    ["2. System Requirements: FR ve NFR; performans, güvenlik, erişilebilirlik", "Bölüm 2.1 (FR-001…024), 2.2 (NFR-001…015), Ek A", "Karşılandı"],
    ["3. Genel mimari diyagram, bileşenler, veri akışı, delivery/deployment, teknoloji", "Şekil 1–3, Tablo 4–6, Bölüm 3.4–3.5, Ek F", "Karşılandı"],
    ["4. Scaling, load balancing, failover, backup, DR", "Bölüm 4, Tablo 7, Ek F (Şekil 11–12)", "Karşılandı"],
    ["5. Authentication, authorization, IAM, network security, data protection", "Bölüm 5, Şekil 4, Tablo 8, Ek E", "Karşılandı"],
    ["6. Kaynak gereksinimleri, tahmini maliyet, optimizasyon, SLA", "Bölüm 6, Tablo 9, Cost_Analysis.xlsx", "Karşılandı"],
    ["7. Alternatifler, gerekçe, avantaj ve sınırlılıklar", "Bölüm 7, Tablo 10", "Karşılandı"],
    ["8. Conclusion; 9. References (metin içi atıf ile eşleşen)", "Bölüm 8–9 (31 kaynak, [n] atıfları)", "Karşılandı"],
    ["Word şablonu zorunlu; başlık ve sayfa düzeni korunmalı", "Şablon dosyası üzerine üretildi; başlıklar, sıra, kenar boşlukları, üst/alt bilgi korundu", "Karşılandı"],
    ["Önerilen uzunluk 10–15 sayfa (kapak ve kaynakça hariç)", "Bölüm 1–8 gövde metni; ekler ayrıca (şablondaki 'Appendix (Optional)')", "Karşılandı — bkz. QA raporu"],
    ["En az bir genel mimari diyagram; bileşen, bağlantı, veri akışı etiketli", "Şekil 1 (numaralı akış), Şekil 2 (AWS), toplam 14 diyagram", "Karşılandı"],
    ["Teknik kararlar gerekçelendirilmeli; metin içi atıf", "Tablo 4, 6, 10; [1]–[31]", "Karşılandı"],
    ["Tek ortak rapor, PDF; dosya adı GrupNo_ProjeAdi_TechnicalReport.pdf", f"{NAME}.pdf", "Karşılandı"],
    ["Teslim haftası 14–20 Aralık 2026, BİDEHA", "Kapak tarihi 14.12.2026; yükleme grup tarafından yapılacak", "Grup aksiyonu"],
]
R.table(RTM, widths=[7.0, 6.4, 2.2], size=7.0, caption="Gereksinim izlenebilirlik matrisi")
R.h2("Appendix E — Security Control Matrix")
SCM = [
    ["Kontrol alanı", "Önleyici", "Tespit edici", "Düzeltici / kurtarıcı", "İlgili gereksinim"],
    ["Kimlik ve erişim", "SSO + MFA, RBAC/ABAC, en az ayrıcalık, SCP", "IAM Access Analyzer, oturum anomalisi", "Token iptali, hesap kilitleme", "FR-001/002, NFR-007"],
    ["Ağ", "Özel alt ağlar, SG zinciri, NACL, VPC endpoint politikası, izin listeli NAT", "VPC Flow Logs, GuardDuty", "SG/NACL acil kuralları (IaC)", "NFR-007"],
    ["Kenar ve API", "WAF yönetilen kurallar, oran sınırı, JWT, istek boyutu sınırı", "WAF logları, API erişim logları", "IP engelleme, throttling artırımı", "NFR-003/007"],
    ["Veri", "TLS 1.2+, KMS CMK (alan başına), RLS, maskeleme, Object Lock", "Macie (opsiyonel), Config kuralları", "PITR, sürümleme, yedekten geri yükleme", "NFR-006/008"],
    ["Sırlar", "Secrets Manager, kodda sır yok, OIDC CI", "Secret scanning (CI)", "Otomatik rotasyon", "NFR-007"],
    ["AI / ajan", "Araç izin listesi, öneri/yürütme ayrımı, Guardrails, girdi izolasyonu", "Politika kararı logu, eval suite, anomali (token sıçraması)", "Ajan devre dışı bırakma, insan devri, sürüm geri alma", "FR-016/023, NFR-015"],
    ["Uygulama yazılımı", "SAST, SCA, imzalı imaj, SBOM, salt-okunur FS", "ECR imaj taraması, Inspector", "Blue/green geri dönüş", "NFR-010"],
    ["Denetim ve uyum", "Değiştirilemez log, görevler ayrılığı", "CloudTrail, Security Hub, hash zinciri doğrulaması", "Olay müdahale runbook'u", "FR-017, NFR-009"],
    ["Gizlilik (KVKK/GDPR)", "Minimizasyon, AB yerleşimi, saklama politikaları, DPIA", "Veri envanteri incelemesi", "İlgili kişi başvuru süreci, ihlal bildirimi (72 sa)", "NFR-008"],
]
R.table(SCM, widths=[2.6, 4.2, 3.3, 3.2, 2.3], size=6.8, caption="Güvenlik kontrol matrisi")
R.h2("Appendix F — Additional Architecture Diagrams")
for n, cap, w in [("01_enterprise_business_architecture", "Kurumsal iş mimarisi — 20 birim ve paylaşımlı teknoloji çekirdeği.", 15.5),
                  ("05_cloud_agnostic_abstraction", "Bulut-agnostik soyutlama (Ports & Adapters) — AWS hedefi, Azure/GCP gelecekteki seçenek, yerel MVP adaptörleri.", 15.5),
                  ("07_data_flow_diagram", "Veri akış diyagramı (Seviye 1) — sınıflandırmaya duyarlı akışlar ve veri depoları.", 16.0),
                  ("08_entity_relationship_diagram", "Varlık-ilişki diyagramı — kurumsal ve ajan varlıkları.", 14.0),
                  ("09_agent_communication_sequence", "Ajan iletişim dizisi — Senaryo A (B2B talebi → onaylı teklif).", 16.0),
                  ("11_scalability_load_balancing", "Ölçeklenebilirlik ve yük dengeleme — istek yolu ve kuyruk yolu.", 16.0),
                  ("12_high_availability_disaster_recovery", "Yüksek erişilebilirlik (Multi-AZ) ve felaket kurtarma (eu-west-1'e backup-and-restore).", 16.0),
                  ("13_deployment_architecture", "Dağıtım mimarisi — CI/CD, hesaplar ve IaC.", 16.0),
                  ("14_mvp_architecture", "Yerel MVP mimarisi (uygulandı; AWS hesabı gerektirmez).", 15.5)]:
    if n in ("07_data_flow_diagram", "11_scalability_load_balancing", "12_high_availability_disaster_recovery", "13_deployment_architecture", "14_mvp_architecture", "09_agent_communication_sequence"):
        R.figure_rotated(D(n), cap.rstrip("."))
    else:
        R.figure(D(n), cap, min(w, 15.2))
R.h2("Appendix G — Local MVP: Scope and Test Results")
R.p("MVP, mimarinin *çalışma mantığını* göstermek için hazırlanmış yerel bir simülasyondur: Python 3 + FastAPI arka uç, SQLite sentetik veri, derleme gerektirmeyen tek sayfalık arayüz (13 ekran, 20 departman). Ajanlar **deterministik mock** ajanlardır; gerçek LLM, gerçek AWS servisi veya gerçek kimlik doğrulama kullanılmaz (demo rolü HTTP başlığı ile seçilir). Bulut servisleri aynı port arayüzlerini uygulayan yerel adaptörlerle (LocalStorage≈S3, InMemoryQueue≈SQS+DLQ, LocalEventBus≈EventBridge, MockModelProvider≈Bedrock) taklit edilir. 11.12.2026'da çalıştırılan 15 otomatik testin tamamı başarılıdır (pytest çıktısı: *MVP_pytest_output.txt*). Bu sonuçlar işlevsel doğruluk testidir; performans veya bulut ölçeğinde benchmark değildir.", align="j", size=9)
TR_ = [["Test", "Doğrulanan davranış", "Sonuç"],
       ["test_all_20_departments_and_22_agents_present", "Tam departman ve ajan kapsamı", "Geçti"],
       ["test_rbac_denies_finance_to_employee / test_hr_salary_masked_for_non_hr", "RBAC ve alan maskeleme", "Geçti"],
       ["test_scenario_a_requires_approval_then_executes", "Paralel ajanlar, onay, yanlış rol ve görevler ayrılığı reddi, onay sonrası yürütme", "Geçti"],
       ["test_no_side_effect_before_approval", "Onay öncesi yan etki yok", "Geçti"],
       ["test_scenario_c_* (2 test)", "Stok rezervasyonu; ödeme reddinde politika reddi", "Geçti"],
       ["test_idempotent_replay_returns_same_workflow", "Idempotency", "Geçti"],
       ["test_prompt_injection_is_blocked", "Prompt injection engelleme", "Geçti"],
       ["test_transient_model_errors_are_retried / test_persistent_failure_goes_to_dlq", "Yeniden deneme ve DLQ", "Geçti"],
       ["test_scenarios_b_d_e_reach_approval / test_scenario_e_requires_executive_role", "B, D, E senaryoları ve rol kısıtı", "Geçti"],
       ["test_audit_chain_valid / test_health_reports_simulation_mode", "Denetim hash zinciri; simülasyon modu beyanı", "Geçti"]]
R.table(TR_, widths=[7.0, 6.8, 1.8], size=7.0, caption="MVP otomatik test sonuçları (15/15 geçti)")
R.figure(os.path.join(SHOTS, "approvals.png"), "MVP — Approval Center (insan onayı; görevler ayrılığı).", 14.5)
R.figure(os.path.join(SHOTS, "agents.png"), "MVP — AI Agent Control Center (22 rol, araç kapsamları, mock token kullanımı).", 14.5)
R.h2("Appendix H — Review of Previously Prepared Team Visuals")
R.p("Önceki taslakta kullanılan görseller teknik doğruluk açısından incelenmiştir. Graphviz ile üretilmiş üç akış diyagramı bu rapordaki daha ayrıntılı diyagramlarla değiştirilmiştir. Yapay zekâ ile üretilmiş iki 'poster' görselinden mavi tonlu olanı aşağıda **yalnızca kavramsal genel bakış** olarak korunmuştur; şu hatalar nedeniyle mimari referans olarak kullanılmamıştır: 'Hegal Agent' yazım hatası; altyapı satırındaki Cognito → API Gateway → Lambda → ECS → RDS → S3 → SQS → CloudWatch okları gerçek bir veri akışı değildir (servisler bu sırayla birbirini çağırmaz); ağ/güvenlik sınırları ve AZ'ler gösterilmemiştir. Çok renkli diğer poster aynı hataları içerdiği ve kurumsal renk paletine uymadığı için kullanılmamıştır. Orijinal Canva kapak tasarımına bu çalışma ortamından erişilemediğinden, kapak zorunlu Word şablonundaki kapak yapısı korunarak hazırlanmıştır.", align="j", size=9)
R.figure(os.path.join(HERE, "legacy_concept_overview.png"), "Ekibin önceki kavramsal genel bakış görseli (yapay zekâ ile üretilmiş; düzeltilmemiş haliyle, yalnızca tarihsel referans — teknik hataları metinde açıklanmıştır).", 14.0)

R.page_number_footer()
out = os.path.join(OUT, NAME + ".docx")
doc.core_properties.title = "Multi-Agent Cloud-Native Multi-Business Enterprise Platform — Technical Report (Group 26)"
doc.core_properties.author = "Group 26 — M. Malek, Z. Esparghami, N. Farisasl"
doc.save(out)
print("saved", out, "figures", R.fig, "tables", R.tab)
