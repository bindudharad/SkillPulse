"""Generate the 14-slide SkillPulse Academic Presentation (.pptx) with real plots, screenshots, and speaker notes."""

from __future__ import annotations

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "reports" / "SkillPulse_Academic_Presentation.pptx"

BG = RGBColor(0xE9, 0xEE, 0xF5)
CARD = RGBColor(0xF6, 0xF9, 0xFD)
INK = RGBColor(0x20, 0x2B, 0x3B)
MUTED = RGBColor(0x63, 0x70, 0x85)
BLUE = RGBColor(0x54, 0x7B, 0xF3)
VIOLET = RGBColor(0x8D, 0x79, 0xED)
MINT = RGBColor(0x3B, 0xB3, 0x9E)
BORDER = RGBColor(0xD3, 0xDC, 0xEA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def set_bg(slide, color=BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, kicker: str, title: str, slide_num: int):
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.28), Inches(10.8), Inches(0.32))
    p = tb.text_frame.paragraphs[0]
    p.text = kicker.upper()
    p.font.name = "Segoe UI"
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = BLUE

    tb2 = slide.shapes.add_textbox(Inches(0.65), Inches(0.56), Inches(11.4), Inches(0.65))
    p2 = tb2.text_frame.paragraphs[0]
    p2.text = title
    p2.font.name = "Segoe UI"
    p2.font.size = Pt(28)
    p2.font.bold = True
    p2.font.color.rgb = INK

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.65), Inches(7.05), Inches(10.0), Inches(0.3))
    fp = ft.text_frame.paragraphs[0]
    fp.text = "SkillPulse — Indian Technology Job Market Intelligence  |  Academic Presentation"
    fp.font.name = "Segoe UI"
    fp.font.size = Pt(10)
    fp.font.color.rgb = MUTED

    pg = slide.shapes.add_textbox(Inches(11.8), Inches(7.05), Inches(0.9), Inches(0.3))
    pgp = pg.text_frame.paragraphs[0]
    pgp.text = f"{slide_num} / 14"
    pgp.alignment = PP_ALIGN.RIGHT
    pgp.font.name = "Segoe UI"
    pgp.font.size = Pt(10)
    pgp.font.bold = True
    pgp.font.color.rgb = BLUE


def add_card(slide, left, top, width, height, title=None, bullets=None, accent=BLUE):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)
    card.adjustments[0] = 0.06

    # Small top accent pill
    pill = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left + 0.2), Inches(top + 0.16), Inches(0.45), Inches(0.06))
    pill.fill.solid()
    pill.fill.fore_color.rgb = accent
    pill.line.fill.background()

    y = top + 0.30
    if title:
        tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(y), Inches(width - 0.4), Inches(0.4))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = "Segoe UI"
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = INK
        y += 0.42

    if bullets:
        tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(y), Inches(width - 0.4), Inches(height - (y - top) - 0.15))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, b in enumerate(bullets):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = f"•  {b}"
            p.space_after = Pt(6)
            p.font.name = "Segoe UI"
            p.font.size = Pt(12.5)
            p.font.color.rgb = INK


def add_kpi(slide, left, top, width, height, label, value, sub, accent=BLUE):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD
    card.line.color.rgb = BORDER
    card.adjustments[0] = 0.1

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.15), Inches(width - 0.36), Inches(height - 0.25))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = label.upper()
    p0.font.name = "Segoe UI"
    p0.font.size = Pt(10)
    p0.font.bold = True
    p0.font.color.rgb = MUTED

    p1 = tf.add_paragraph()
    p1.text = value
    p1.font.name = "Segoe UI"
    p1.font.size = Pt(24)
    p1.font.bold = True
    p1.font.color.rgb = accent
    p1.space_before = Pt(4)

    p2 = tf.add_paragraph()
    p2.text = sub
    p2.font.name = "Segoe UI"
    p2.font.size = Pt(10.5)
    p2.font.color.rgb = INK
    p2.space_before = Pt(3)


def set_notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


def add_image_safe(slide, path: Path, left, top, width=None, height=None):
    if path.exists():
        kwargs = {}
        if width is not None:
            kwargs["width"] = Inches(width)
        if height is not None:
            kwargs["height"] = Inches(height)
        slide.shapes.add_picture(str(path), Inches(left), Inches(top), **kwargs)


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # SLIDE 1 — Title
    s = prs.slides.add_slide(blank)
    set_bg(s)
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.14))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()

    badge = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.85), Inches(1.1), Inches(4.8), Inches(0.45))
    badge.fill.solid()
    badge.fill.fore_color.rgb = CARD
    badge.line.color.rgb = BORDER
    bp = badge.text_frame.paragraphs[0]
    bp.text = "  INDIA TECHNOLOGY JOB MARKET INTELLIGENCE"
    bp.font.name = "Segoe UI"
    bp.font.size = Pt(11)
    bp.font.bold = True
    bp.font.color.rgb = BLUE

    tb = s.shapes.add_textbox(Inches(0.85), Inches(1.8), Inches(11.6), Inches(2.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "SkillPulse"
    p.font.name = "Segoe UI"
    p.font.size = Pt(54)
    p.font.bold = True
    p.font.color.rgb = INK

    p2 = tf.add_paragraph()
    p2.text = "AI-Powered Job Skill Demand Analysis & Trend Forecasting for the Indian Technology Job Market"
    p2.font.name = "Segoe UI"
    p2.font.size = Pt(22)
    p2.font.color.rgb = BLUE
    p2.space_before = Pt(10)

    add_card(
        s, 0.85, 4.5, 11.6, 2.0,
        title="Academic Project Submission",
        bullets=[
            "Student: [Insert Student Name]  |  Roll No: [Insert Roll Number]  |  Institution: [Insert University Name]",
            "Supervisor: [Insert Supervisor Name]  |  Verified Build: 32,438 Jobs · 1,350 Clustered Skills · 19 Flask APIs · 17/17 Tests Passed",
        ],
        accent=VIOLET,
    )
    set_notes(s, "Welcome examiners. SkillPulse is an end-to-end Data Science, NLP, Machine Learning, and full-stack web platform analyzing real Indian technology job-market data with strict data governance and honest forecasting readiness.")

    # SLIDE 2 — Problem Statement & Motivation
    s = prs.slides.add_slide(blank)
    set_bg(s)
    add_header(s, "Context & Rationale", "Problem Statement & Motivation", 2)
    add_card(
        s, 0.65, 1.45, 5.85, 5.2,
        title="Key Challenges in Raw Job-Market Data",
        bullets=[
            "Duplicate job–skill relationships inflate demand rankings (1,847 duplicates found).",
            "Recruiter emails & Indian phone numbers appear in unstructured descriptions (PII risk).",
            "Non-standard city spellings & malformed coordinate files break geographic maps.",
            "80.34% of postings omit salary; naive zero-imputation corrupts compensation stats.",
            "Short snapshot windows are frequently misrepresented as multi-year forecasts.",
        ],
        accent=BLUE,
    )
    add_card(
        s, 6.8, 1.45, 5.85, 5.2,
        title="Motivation & Academic Value",
        bullets=[
            "Students & educators need evidence-based guidance on which technical skills matter most.",
            "Distinguish core broad-market skills (Python, Java, SQL) from specialized high-pay tools.",
            "Enforce denominator discipline: never mix posting-level Naukri data with Jobspiq aggregates.",
            "Deliver a reproducible, privacy-safe ML + Flask + React platform ready for live demo.",
        ],
        accent=MINT,
    )
    set_notes(s, "Highlight the five concrete data engineering problems we discovered in real Indian job datasets and why solving them rigorously is the foundation of SkillPulse.")

    # SLIDE 3 — Project Objectives
    s = prs.slides.add_slide(blank)
    set_bg(s)
    add_header(s, "Goals", "Project Objectives", 3)
    add_card(s, 0.65, 1.45, 3.85, 2.5, "1. Data Governance", ["Preserve 166 raw source files untouched.", "Verify 39/39 canonical datasets via SHA-256."], BLUE)
    add_card(s, 4.75, 1.45, 3.85, 2.5, "2. Privacy & Cleaning", ["Redact all emails & Indian mobile numbers.", "Deduplicate (job_id, canonical_skill_id) links."], VIOLET)
    add_card(s, 8.85, 1.45, 3.85, 2.5, "3. NLP & ESCO Taxonomy", ["Rule-based phrase & alias extraction.", "Normalize skills to EU ESCO v1.1.1 taxonomy."], MINT)
    add_card(s, 0.65, 4.2, 3.85, 2.5, "4. Multi-Angle Analytics", ["Demand share, 304 cities, 19 tech roles.", "Honest disclosed-salary statistics (NaN-safe)."], MINT)
    add_card(s, 4.75, 4.2, 3.85, 2.5, "5. K-Means ML Pipeline", ["Train, evaluate & persist scikit-learn Pipeline.", "Serve live model outputs via Flask REST API."], BLUE)
    add_card(s, 8.85, 4.2, 3.85, 2.5, "6. Responsive UI & QA", ["Light-neumorphic React 18 SPA (10/10 viewports).", "Honest forecasting gate & 17 automated tests."], VIOLET)
    set_notes(s, "Walk through the six structured objectives covering governance, privacy, NLP/ESCO, analytics, persisted K-Means ML, and full-stack QA.")

    # SLIDE 4 — Existing System vs Proposed Solution
    s = prs.slides.add_slide(blank)
    set_bg(s)
    add_header(s, "Comparative Analysis", "Existing Systems vs. Proposed SkillPulse Solution", 4)
    add_card(
        s, 0.65, 1.45, 5.85, 5.2,
        title="Existing Notebooks & Static Reports",
        bullets=[
            "Raw keyword counts without deduplication or canonical taxonomy.",
            "No automated PII scrubbing of recruiter contact details.",
            "Missing salaries often replaced with 0 or silently dropped.",
            "No persisted ML inference pipeline or REST API layer.",
            "No interactive cross-filtering across roles, cities, and clusters.",
        ],
        accent=VIOLET,
    )
    add_card(
        s, 6.8, 1.45, 5.85, 5.2,
        title="Proposed SkillPulse Platform",
        bullets=[
            "Immutable sources/ + SHA-256 verification (verify_storage.py).",
            "6,662 emails & 11,172 Indian phones scrubbed (0 PII in all 19 APIs).",
            "Missing salaries preserved as NaN; 19.66% disclosure caveat always shown.",
            "Persisted sklearn Pipeline (.joblib) verified in isolated fresh process.",
            "Interactive light-neumorphic React 18 SPA + honest SARIMAX readiness gate.",
        ],
        accent=BLUE,
    )
    set_notes(s, "Contrast typical ad-hoc notebooks with SkillPulse's production-style governance, privacy controls, persisted ML pipeline, and verified UI.")

    # SLIDE 5 — System Architecture
    s = prs.slides.add_slide(blank)
    set_bg(s)
    add_header(s, "Engineering Design", "Layered System Architecture", 5)
    boxes = [
        ("1. Immutable Sources", "sources/ (166 files)\nNaukri · Jobspiq · ESCO · Cities", BLUE),
        ("2. Data & NLP Pipeline", "PII Redaction · Deduplication\nESCO Normalization · Geocoding", VIOLET),
        ("3. ML & Canonical Data", "data/processed/\nskill_demand_kmeans.joblib", MINT),
        ("4. Flask REST API", "19 Registered Routes (:5000)\nCached DataStore · Safe Fallbacks", BLUE),
        ("5. React 18 SPA", "9 Pages + 3D Hero (:5173)\nLight Neumorphism · Recharts", VIOLET),
    ]
    for idx, (t, body, col) in enumerate(boxes):
        x = 0.55 + idx * 2.52
        add_card(s, x, 1.75, 2.28, 3.0, t, body.split("\n"), col)
        if idx < 4:
            arr = s.shapes.add_textbox(Inches(x + 2.27), Inches(2.95), Inches(0.28), Inches(0.4))
            ap = arr.text_frame.paragraphs[0]
            ap.text = "→"
            ap.font.size = Pt(22)
            ap.font.bold = True
            ap.font.color.rgb = BLUE
    add_card(
        s, 0.55, 5.05, 12.2, 1.65,
        title="Verification & Reliability Guardrails",
        bullets=[
            "17/17 automated pytest checks (including isolated subprocess .joblib verification and missing-model fallback).",
            "Warm API latency: 4.0 ms – 102.2 ms across all 19 routes; 10/10 concurrent requests HTTP 200; restricted local CORS.",
        ],
        accent=MINT,
    )
    set_notes(s, "Explain the 5-stage pipeline from immutable raw archives through PII-redacted processing, persisted scikit-learn K-Means, 19-route Flask API, to the React 18 SPA.")

    # SLIDE 6 — Dataset Sources & Statistics
    s = prs.slides.add_slide(blank)
    set_bg(s)
    add_header(s, "Data Provenance", "Dataset Sources & Verified Corpus Statistics", 6)
    add_kpi(s, 0.65, 1.45, 2.85, 1.55, "Cleaned Tech Jobs", "32,438", "19 canonical role categories", BLUE)
    add_kpi(s, 3.7, 1.45, 2.85, 1.55, "Unique Job-Skill Links", "239,262", "0 duplicate pairs remaining", VIOLET)
    add_kpi(s, 6.75, 1.45, 2.85, 1.55, "Canonical Skills", "18,468", "23.41% ESCO v1.1.1 direct match", MINT)
    add_kpi(s, 9.8, 1.45, 2.85, 1.55, "Geocoded Postings", "95.08%", "30,841 jobs across 304 cities", BLUE)
    add_card(
        s, 0.65, 3.3, 12.0, 3.35,
        title="Strict Dataset Separation & Licensing Governance",
        bullets=[
            "Primary Naukri corpus (32,438 jobs) is never merged with Jobspiq aggregate snapshots (76 skills × 2) or the 6-role Data/AI scrape.",
            "Jobspiq snapshots (2026-10-18, 2026-11-01): Verified CC BY 4.0 with mandatory attribution.",
            "EU Commission ESCO v1.1.1: Upstream CC BY 4.0 / Decision 2011/833/EU ('This service uses the ESCO classification of the European Commission').",
            "Primary Naukri/Kaggle datasets & local Tabiya packaging remain VERIFICATION_REQUIRED and are excluded from public redistribution.",
        ],
        accent=VIOLET,
    )
    set_notes(s, "Emphasize verified corpus statistics, strict denominator separation between Naukri and Jobspiq, and honest licensing governance.")

    # SLIDE 7 — Data Preprocessing & PII Protection
    s = prs.slides.add_slide(blank)
    set_bg(s)
    add_header(s, "Data Engineering", "Data Preprocessing, Deduplication & PII Protection", 7)
    add_card(
        s, 0.65, 1.45, 5.85, 5.2,
        title="Privacy-by-Design PII Redaction",
        bullets=[
            "scripts/redact_pii.py scrubbed 6,662 recruiter emails and 11,172 Indian mobile numbers.",
            "Preserved 12-digit job IDs and postal codes without false redaction.",
            "All downstream NLP, ML, and Flask services read exclusively from redacted outputs.",
            "Live regex scan across all 19 Flask API responses confirmed 0 PII leaks.",
        ],
        accent=MINT,
    )
    add_card(
        s, 6.8, 1.45, 5.85, 5.2,
        title="Cleaning, Deduplication & Salary Integrity",
        bullets=[
            "Removed 1,847 duplicate (job_id, canonical_skill_id) rows (241,109 → 239,262).",
            "Replaced malformed india_city_coords.csv with clean city-coords.json + india_cities.csv.",
            "Excluded 161 ambiguous & 1,436 unmatched cities instead of inventing coordinates.",
            "Disclosed salaries: 6,376 / 32,438 (19.66%, median ₹9.0 LPA); missing kept as NaN.",
        ],
        accent=BLUE,
    )
    set_notes(s, "Explain how privacy and data hygiene are enforced before any analytics or ML runs, including why missing salaries are never turned into zero.")

    # SLIDE 8 — NLP & ESCO Skill Extraction
    s = prs.slides.add_slide(blank)
    set_bg(s)
    add_header(s, "Text Engineering", "Rule-Based NLP & ESCO v1.1.1 Normalization", 8)
    add_card(
        s, 0.65, 1.45, 5.85, 5.2,
        title="Deterministic Extraction (Distinct from ML)",
        bullets=[
            "scripts/extract_skills_nlp.py performs rule-based dictionary matching, word-boundary regexes, and alias expansion.",
            "Extracted 66,230 deduplicated skill mentions across 18,563 redacted job descriptions.",
            "Clearly distinguished from trained deep-learning NER — no exaggerated 'AI' claims.",
            "Pilot 12-description check achieved F1 = 1.0000; blank 200-sample annotation template provided for future rigorous evaluation.",
        ],
        accent=BLUE,
    )
    add_card(
        s, 6.8, 1.45, 5.85, 5.2,
        title="ESCO v1.1.1 Taxonomy Normalization",
        bullets=[
            "Matched 56,020 / 239,262 job–skill links (23.41%) directly to EU ESCO v1.1.1 labels (98,319 taxonomy terms).",
            "Unmatched modern technologies (e.g., cloud/DevOps frameworks) preserved as clean canonical tokens.",
            "All 18,468 canonical skills classified into technical domains (Data Science, Software Dev, Cloud, DevOps, AI/ML, Database).",
        ],
        accent=VIOLET,
    )
    set_notes(s, "Clarify for examiners that SkillPulse's NLP stage is deterministic rule-based + ESCO taxonomy matching, separate from our trained K-Means ML model.")

    # SLIDE 9 — Demand, Geographic & Salary Analytics
    s = prs.slides.add_slide(blank)
    set_bg(s)
    add_header(s, "Market Intelligence", "Skill Demand, Geographic & Salary Analytics", 9)
    add_kpi(s, 0.65, 1.45, 3.8, 1.5, "Top Demanded Skill", "Python (15.29%)", "4,959 jobs · ₹18.0 LPA median (n=697)", BLUE)
    add_kpi(s, 4.75, 1.45, 3.8, 1.5, "Leading Tech Hub", "Bangalore", "9,415 tech jobs (29.0% of corpus)", VIOLET)
    add_kpi(s, 8.85, 1.45, 3.8, 1.5, "Disclosed Salary Sample", "6,376 (19.66%)", "Median ₹9.0 LPA across disclosed jobs", MINT)
    add_card(
        s, 0.65, 3.25, 12.0, 3.4,
        title="Verified Analytical Highlights & Denominator Discipline",
        bullets=[
            "Demand Share (%) = (Unique relevant jobs mentioning skill / Total relevant jobs in filter scope) × 100.",
            "Percentages do not sum to 100% because each posting requests multiple skills simultaneously.",
            "Role Analysis covers 19 tech career tracks (Software Engineer, Data Scientist, ML / AI Engineer, DevOps, etc.).",
            "Salary Insights always display disclosure counts (n) and caveat employer disclosure bias (80.34% undisclosed).",
        ],
        accent=BLUE,
    )
    set_notes(s, "Walk through the verified demand share formula, Bangalore's leading share, Docker/Python profiles, and strict salary disclosure transparency.")

    # SLIDE 10 — K-Means Feature Engineering & Training
    s = prs.slides.add_slide(blank)
    set_bg(s)
    add_header(s, "Machine Learning", "K-Means Skill Demand Clustering Pipeline", 10)
    add_card(
        s, 0.65, 1.45, 5.85, 5.2,
        title="8 Engineered Features (1,350 Eligible Skills)",
        bullets=[
            "Unit of observation: 1 canonical skill with job_count >= 25 (1,350 of 18,468).",
            "1. log_job_count  |  2. demand_pct",
            "3. role_coverage_pct  |  4. city_coverage_pct",
            "5. median_salary_lpa (NaN when disclosed < 5; 431 skills)",
            "6. mean_min_experience  |  7. fresher_share_pct",
            "8. remote_hybrid_share_pct",
        ],
        accent=BLUE,
    )
    add_card(
        s, 6.8, 1.45, 5.85, 5.2,
        title="Persisted scikit-learn Pipeline",
        bullets=[
            "Pipeline: SimpleImputer(median) → StandardScaler() → KMeans(n_clusters=5, random_state=42, n_init=20).",
            "Trained on full 8D standardized space (2D PCA used for plotting only).",
            "Saved to models/saved_models/skill_demand_kmeans.joblib + metadata JSON.",
            "Fresh-process subprocess verification: 1,350 / 1,350 (100%) exact prediction match.",
            "Served live via GET /api/ml/skill-clusters with graceful missing-model fallback.",
        ],
        accent=MINT,
    )
    set_notes(s, "Detail the 8 numerical features, why log_job_count and StandardScaler are required, how missing salaries are imputed inside the pipeline, and fresh-process verification.")

    # SLIDE 11 — Model Evaluation & Cluster Interpretation
    s = prs.slides.add_slide(blank)
    set_bg(s)
    add_header(s, "ML Evaluation", "Model Validation (K=5) & 5 Cross-Sectional Clusters", 11)
    add_image_safe(s, ROOT / "reports" / "ml" / "kmeans_elbow_plot.png", 0.55, 1.38, width=5.95)
    add_image_safe(s, ROOT / "reports" / "ml" / "kmeans_cluster_visualization.png", 6.75, 1.38, width=5.95)
    add_card(
        s, 0.55, 4.95, 12.15, 1.95,
        title="Verified Metrics (K=5) & 5 Segments — Honest K=2 vs K=5 Trade-Off",
        bullets=[
            "Silhouette = 0.2549 (best for K>=3; K=2 is 0.3238 but overly coarse)  |  CH = 391.18  |  DB = 1.2431  |  Inertia = 4,992.21  |  4-Seed ARI = 0.9755.",
            "C3 Core Broad-Market (35; Python, Java, SQL, ₹15.5L) · C1 Cross-Role Generalist (242; ₹12.75L) · C0 High-Pay Specialized (216; PyTorch/Airflow, ₹18.0L) · C2 Domain-Specific (637; SAP/Salesforce, ₹7.5L) · C4 Entry-Level Accessible (220; 51.5% fresher, ₹4.0L).",
        ],
        accent=VIOLET,
    )
    set_notes(s, "Explain the real elbow/silhouette and 2D PCA plots, address why K=5 beats K=2 for actionable segmentation, and highlight 0.9755 multi-seed ARI stability.")

    # SLIDE 12 — Live Application Screenshots & Tech Stack
    s = prs.slides.add_slide(blank)
    set_bg(s)
    add_header(s, "Full-Stack Delivery", "Live Light-Neumorphic Dashboard & Verified QA", 12)
    add_image_safe(s, ROOT / "reports" / "qa" / "final" / "step_62_shot_2_overview_1440x900_reverify.png", 0.55, 1.4, width=5.95)
    add_image_safe(s, ROOT / "reports" / "qa" / "final" / "step_64_shot_1_clustering_1440x900_reverify.png", 6.75, 1.4, width=5.95)
    add_card(
        s, 0.55, 5.25, 12.15, 1.6,
        title="Verified Stack & Quality Assurance",
        bullets=[
            "Stack: Python 3.10 · Flask (19 routes, 4–102 ms) · scikit-learn · React 18 · Vite 5 · Recharts · Light Neumorphism (#e9eef5) · 3D Orbital Hero.",
            "QA: 17/17 pytest passed · 0 ESLint errors · Vite build passed · 10/10 viewports (320×640 to 1920×1080) passed with 0 console/API errors.",
        ],
        accent=BLUE,
    )
    set_notes(s, "Show the real captured screenshots of the Overview (with 3D Skill Universe hero) and the live K-Means Skill Clustering page displaying all 5 clusters.")

    # SLIDE 13 — Limitations & Future Scope
    s = prs.slides.add_slide(blank)
    set_bg(s)
    add_header(s, "Scientific Integrity", "Known Limitations & Future Enhancements", 13)
    add_card(
        s, 0.65, 1.45, 5.85, 5.2,
        title="Transparent Project Limitations",
        bullets=[
            "Forecasting Gate: Only 2 Jobspiq snapshots (2026-10-18, 2026-11-01, 14 days apart) exist; SARIMAX is intentionally disabled.",
            "Salary Disclosure Bias: Only 19.66% (6,376) of postings disclose compensation.",
            "Geographic Exclusions: 4.92% (1,597) ambiguous/unmatched cities excluded.",
            "Exports: Browser Print / Save as PDF supported; dedicated server PDF/Excel exports not implemented.",
            "Licensing: Naukri/Kaggle datasets kept local/academic-only (VERIFICATION_REQUIRED).",
        ],
        accent=VIOLET,
    )
    add_card(
        s, 6.8, 1.45, 5.85, 5.2,
        title="Planned Future Enhancements",
        bullets=[
            "Scheduled monthly Jobspiq snapshot ingestion (12–24+ months) to train SARIMAX/Prophet with chronological MAE & RMSE validation.",
            "200+ description human-annotated NLP benchmark (template ready) & fine-tuned NER.",
            "Dedicated server-side downloadable PDF & Excel (.xlsx) report endpoints.",
            "Frontend Vite manualChunks code-splitting for smaller initial JS bundle.",
        ],
        accent=MINT,
    )
    set_notes(s, "Examiners value honesty. Emphasize why refusing to train SARIMAX on 2 snapshots and documenting salary/export/licence boundaries strengthens the academic rigor of SkillPulse.")

    # SLIDE 14 — Conclusion
    s = prs.slides.add_slide(blank)
    set_bg(s)
    add_header(s, "Summary", "Conclusion & Demonstration Readiness", 14)
    add_kpi(s, 0.65, 1.5, 2.85, 1.5, "Automated Tests", "17 / 17", "pytest ML + API + PII suite", BLUE)
    add_kpi(s, 3.7, 1.5, 2.85, 1.5, "Responsive QA", "10 / 10", "320px to 1920px viewports", MINT)
    add_kpi(s, 6.75, 1.5, 2.85, 1.5, "Cluster Stability", "0.9755", "Mean 4-seed ARI (K = 5)", VIOLET)
    add_kpi(s, 9.8, 1.5, 2.85, 1.5, "PII Leakage", "0 Hits", "Across all 19 Flask routes", BLUE)
    add_card(
        s, 0.65, 3.35, 12.0, 3.2,
        title="Key Takeaways",
        bullets=[
            "SkillPulse delivers an end-to-end, reproducible, privacy-safe Indian technology skill intelligence platform.",
            "Combines governed data engineering, ESCO v1.1.1 normalization, persisted K-Means ML, and a responsive light-neumorphic dashboard.",
            "Classified DEMONSTRATION READY with 0 critical/high/medium defects and complete viva & demo documentation.",
            "Thank you! Ready for live demonstration at http://127.0.0.1:5173/ and examiner Q&A.",
        ],
        accent=BLUE,
    )
    set_notes(s, "Conclude by summarizing the verified engineering metrics and transitioning smoothly into the live demo at http://127.0.0.1:5173/.")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PATH))
    print(f"SAVED_PPTX: {OUT_PATH} ({OUT_PATH.stat().st_size:,} bytes, {len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
