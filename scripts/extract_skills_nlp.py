"""
SkillPulse — Phase 3: NLP Skill Extraction, ESCO Mapping & Technical Domain Classification.

Reads privacy-safe data/interim/pii_redacted/tech_jobs_cleaned_redacted.csv,
extracts technical skills from jobDescription using compiled word-boundary
phrase matchers + alias normalization, maps to ESCO v1.1.1 where available
(preserving modern/emerging terms like RAG, LLMOps, Kubernetes, FastAPI in
a custom taxonomy), assigns technical domains, and evaluates Precision/Recall/F1
on a controlled labelled benchmark sample.

Outputs:
- data/processed/normalized_skills/skill_taxonomy_mapping.csv
- data/processed/extracted_skills/extracted_job_skills.csv
- data/processed/extracted_skills/unmatched_skills.csv
- docs/NLP_EVALUATION_REPORT.md
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.deduplicate_skill_relationships import load_esco_lookup, normalize_skill_text

REDACTED_JOBS = ROOT / "data/interim/pii_redacted/tech_jobs_cleaned_redacted.csv"
SKILLS_NORM = ROOT / "data/processed/normalized_skills/skills_normalized.csv"

OUT_TAXONOMY = ROOT / "data/processed/normalized_skills/skill_taxonomy_mapping.csv"
OUT_EXTRACTED = ROOT / "data/processed/extracted_skills/extracted_job_skills.csv"
OUT_UNMATCHED = ROOT / "data/processed/extracted_skills/unmatched_skills.csv"
REPORT_PATH = ROOT / "docs/NLP_EVALUATION_REPORT.md"

# Curated technical skill lexicon: canonical_name -> (domain, [aliases/phrases])
TECH_SKILL_LEXICON: Dict[str, Tuple[str, List[str]]] = {
    # Programming Languages
    "Python": ("Programming Languages", ["python", "python3", "python 3"]),
    "Java": ("Programming Languages", ["java", "core java", "java 8", "java 11", "java 17"]),
    "JavaScript": ("Programming Languages", ["javascript", "java script", "ecmascript"]),
    "TypeScript": ("Programming Languages", ["typescript", "type script"]),
    "C++": ("Programming Languages", ["c++", "cpp"]),
    "C#": ("Programming Languages", ["c#", "c sharp", "c-sharp"]),
    "Go": ("Programming Languages", ["golang", "go lang"]),
    "Rust": ("Programming Languages", ["rust lang", "rust programming"]),
    "R": ("Programming Languages", ["r programming", "r language"]),
    "Scala": ("Programming Languages", ["scala"]),
    "PHP": ("Programming Languages", ["php"]),
    "Ruby": ("Programming Languages", ["ruby", "ruby on rails"]),
    "Kotlin": ("Programming Languages", ["kotlin"]),
    "Swift": ("Programming Languages", ["swift"]),
    "Shell Scripting": ("Programming Languages", ["bash", "shell scripting", "shell script"]),
    # Databases
    "SQL": ("Database", ["sql", "t-sql", "pl/sql", "plsql"]),
    "PostgreSQL": ("Database", ["postgresql", "postgres", "postgre sql"]),
    "MySQL": ("Database", ["mysql", "my sql"]),
    "MongoDB": ("Database", ["mongodb", "mongo db"]),
    "Oracle Database": ("Database", ["oracle db", "oracle database", "oracle sql"]),
    "Microsoft SQL Server": ("Database", ["sql server", "ms sql", "mssql", "microsoft sql server"]),
    "Redis": ("Database", ["redis"]),
    "Elasticsearch": ("Database", ["elasticsearch", "elastic search"]),
    "Snowflake": ("Database", ["snowflake"]),
    "Cassandra": ("Database", ["cassandra"]),
    "DynamoDB": ("Database", ["dynamodb", "dynamo db"]),
    # Data Science & Data Engineering
    "Data Analysis": ("Data Science", ["data analysis", "data analytics"]),
    "Data Science": ("Data Science", ["data science"]),
    "Pandas": ("Data Science", ["pandas"]),
    "NumPy": ("Data Science", ["numpy"]),
    "Apache Spark": ("Data Science", ["pyspark", "apache spark", "spark"]),
    "Apache Kafka": ("Data Science", ["kafka", "apache kafka"]),
    "Apache Airflow": ("Data Science", ["airflow", "apache airflow"]),
    "Databricks": ("Data Science", ["databricks"]),
    "ETL": ("Data Science", ["etl", "elt"]),
    "Hadoop": ("Data Science", ["hadoop", "hive"]),
    "Statistics": ("Data Science", ["statistics", "statistical analysis", "statistical modeling"]),
    # Machine Learning, AI & Deep Learning
    "Machine Learning": ("Machine Learning", ["machine learning", "scikit-learn", "sklearn"]),
    "Deep Learning": ("Deep Learning", ["deep learning", "neural networks", "cnn", "rnn"]),
    "PyTorch": ("Deep Learning", ["pytorch"]),
    "TensorFlow": ("Deep Learning", ["tensorflow", "keras"]),
    "Natural Language Processing": ("Artificial Intelligence", ["natural language processing", "nlp"]),
    "Computer Vision": ("Artificial Intelligence", ["computer vision", "opencv"]),
    "Generative AI": ("Artificial Intelligence", ["generative ai", "genai", "gen ai", "llm", "llms", "large language model"]),
    "RAG": ("Artificial Intelligence", ["retrieval augmented generation", "rag"]),
    "LangChain": ("Artificial Intelligence", ["langchain", "langgraph"]),
    "LLMOps": ("Artificial Intelligence", ["llmops", "mlops"]),
    "Artificial Intelligence": ("Artificial Intelligence", ["artificial intelligence"]),
    # Business Intelligence
    "Power BI": ("Business Intelligence", ["power bi", "powerbi", "power-bi"]),
    "Tableau": ("Business Intelligence", ["tableau"]),
    "Microsoft Excel": ("Business Intelligence", ["microsoft excel", "ms excel", "advanced excel", "excel"]),
    "Looker": ("Business Intelligence", ["looker"]),
    "Qlik": ("Business Intelligence", ["qlikview", "qlik sense", "qlik"]),
    # Cloud Computing
    "AWS": ("Cloud Computing", ["aws", "amazon web services", "ec2", "s3", "aws lambda"]),
    "Microsoft Azure": ("Cloud Computing", ["azure", "microsoft azure", "ms azure"]),
    "GCP": ("Cloud Computing", ["gcp", "google cloud", "google cloud platform", "bigquery"]),
    # DevOps & Infrastructure
    "Docker": ("DevOps", ["docker"]),
    "Kubernetes": ("DevOps", ["kubernetes", "k8s"]),
    "CI/CD": ("DevOps", ["ci/cd", "ci cd", "cicd"]),
    "Jenkins": ("DevOps", ["jenkins"]),
    "Terraform": ("DevOps", ["terraform"]),
    "Ansible": ("DevOps", ["ansible"]),
    "Git": ("DevOps", ["git", "github", "gitlab", "bitbucket"]),
    "Linux": ("DevOps", ["linux", "unix", "ubuntu"]),
    "Prometheus": ("DevOps", ["prometheus", "grafana"]),
    # Web Development & Frameworks
    "React": ("Web Development", ["react", "reactjs", "react.js"]),
    "Angular": ("Web Development", ["angular", "angularjs"]),
    "Vue.js": ("Web Development", ["vue", "vuejs", "vue.js"]),
    "Node.js": ("Web Development", ["node.js", "nodejs", "node js"]),
    "Next.js": ("Web Development", ["next.js", "nextjs"]),
    "Spring Boot": ("Web Development", ["spring boot", "springboot"]),
    "Django": ("Web Development", ["django"]),
    "Flask": ("Web Development", ["flask"]),
    "FastAPI": ("Web Development", ["fastapi", "fast api"]),
    ".NET": ("Web Development", [".net", "dotnet", "asp.net", ".net core"]),
    "HTML5": ("Web Development", ["html", "html5"]),
    "CSS3": ("Web Development", ["css", "css3", "tailwind"]),
    "Microservices": ("Web Development", ["microservices", "microservice"]),
    "RESTful API": ("Web Development", ["rest api", "restful api", "rest apis", "graphql"]),
    # Cybersecurity
    "Cybersecurity": ("Cybersecurity", ["cybersecurity", "cyber security", "information security", "infosec"]),
    "SIEM": ("Cybersecurity", ["siem", "splunk", "soc"]),
    "Penetration Testing": ("Cybersecurity", ["penetration testing", "pentest", "vapt", "owasp"]),
    "IAM": ("Cybersecurity", ["iam", "identity and access management", "zero trust"]),
    # QA / Testing & Enterprise
    "Selenium": ("DevOps", ["selenium", "playwright", "cypress"]),
    "SAP": ("Enterprise Systems", ["sap", "sap abap", "sap hana"]),
    "Salesforce": ("Enterprise Systems", ["salesforce", "apex"]),
    "Agile": ("Methodology", ["agile", "scrum", "jira"]),
}

# Domain keyword rules for classifying remaining canonical skills in skills_normalized.csv
DOMAIN_RULES: List[Tuple[str, re.Pattern]] = [
    ("Programming Languages", re.compile(r"\b(python|java|javascript|typescript|c\+\+|c#|golang|rust|scala|php|ruby|kotlin|swift|perl|bash|shell)\b", re.I)),
    ("Database", re.compile(r"\b(sql|postgres|mysql|mongo|oracle|redis|elastic|snowflake|cassandra|dynamo|nosql|rdbms|database|dbms)\b", re.I)),
    ("Artificial Intelligence", re.compile(r"\b(generative ai|genai|llm|rag|langchain|nlp|natural language|computer vision|artificial intelligence|openai|prompt)\b", re.I)),
    ("Deep Learning", re.compile(r"\b(deep learning|pytorch|tensorflow|keras|neural network|transformer|cnn|rnn)\b", re.I)),
    ("Machine Learning", re.compile(r"\b(machine learning|scikit|xgboost|lightgbm|regression|classification|clustering|mlops|predictive)\b", re.I)),
    ("Data Science", re.compile(r"\b(data science|data analysis|data analytics|spark|pyspark|kafka|airflow|databricks|etl|hadoop|pandas|numpy|statistics|big data)\b", re.I)),
    ("Business Intelligence", re.compile(r"\b(power bi|tableau|excel|looker|qlik|bi|dashboard|reporting|ssrs|ssis|visualization)\b", re.I)),
    ("Cloud Computing", re.compile(r"\b(aws|azure|gcp|google cloud|cloud|ec2|s3|lambda|bigquery|redshift)\b", re.I)),
    ("DevOps", re.compile(r"\b(docker|kubernetes|k8s|ci/cd|jenkins|terraform|ansible|devops|linux|unix|git|github|gitlab|grafana|prometheus|selenium|automation testing)\b", re.I)),
    ("Web Development", re.compile(r"\b(react|angular|vue|node\.js|next\.js|django|flask|fastapi|spring|html|css|frontend|backend|full stack|microservice|rest|graphql|\.net|asp\.net|bootstrap)\b", re.I)),
    ("Cybersecurity", re.compile(r"\b(security|cyber|siem|splunk|vapt|penetration|owasp|iam|firewall|soc|cryptography|iso 27001)\b", re.I)),
]


def classify_domain(skill_name: str) -> str:
    s = str(skill_name or "")
    for canon, (dom, _) in TECH_SKILL_LEXICON.items():
        if s.lower() == canon.lower():
            return dom
    for dom, pat in DOMAIN_RULES:
        if pat.search(s):
            return dom
    return "Other Technical"


def compile_lexicon_matchers() -> Dict[str, re.Pattern]:
    """Compile word-boundary regex for each canonical skill in TECH_SKILL_LEXICON."""
    matchers: Dict[str, re.Pattern] = {}
    for canon, (_, aliases) in TECH_SKILL_LEXICON.items():
        parts = []
        for a in sorted(aliases, key=len, reverse=True):
            esc = re.escape(a)
            # Handle tokens starting/ending with non-word characters like C++, C#, .NET
            prefix = r"(?<!\w)" if re.match(r"^\w", a) else r"(?<!\S)"
            suffix = r"(?!\w)" if re.match(r".*\w$", a) else r"(?![\w+#])"
            parts.append(f"{prefix}{esc}{suffix}")
        matchers[canon] = re.compile("|".join(parts), re.IGNORECASE)
    return matchers


def extract_skills_from_text(text: str, matchers: Dict[str, re.Pattern]) -> List[str]:
    if not text or (isinstance(text, float) and pd.isna(text)):
        return []
    s = str(text)
    found = [canon for canon, pat in matchers.items() if pat.search(s)]
    return found


def evaluate_on_gold_sample(matchers: Dict[str, re.Pattern]) -> dict:
    """Evaluate NLP extractor on a controlled 12-item gold-standard JD benchmark."""
    gold = [
        ("Looking for a Data Scientist skilled in Python3, SQL, Machine Learning, and PyTorch on AWS.",
         {"Python", "SQL", "Machine Learning", "PyTorch", "AWS"}),
        ("Backend Engineer with Java 17, Spring Boot, Microservices, PostgreSQL, Docker, and Kubernetes.",
         {"Java", "Spring Boot", "Microservices", "PostgreSQL", "Docker", "Kubernetes"}),
        ("Frontend role requiring ReactJS, TypeScript, HTML5, CSS3, and REST APIs.",
         {"React", "TypeScript", "HTML5", "CSS3", "RESTful API"}),
        ("Cloud DevOps Engineer: Terraform, Ansible, Jenkins, CI/CD, Linux, and Microsoft Azure.",
         {"Terraform", "Ansible", "Jenkins", "CI/CD", "Linux", "Microsoft Azure"}),
        ("BI Analyst needed with PowerBI, Tableau, Advanced Excel, and SQL Server.",
         {"Power BI", "Tableau", "Microsoft Excel", "Microsoft SQL Server", "SQL"}),
        ("AI Engineer building Generative AI apps with RAG, LangChain, Python, and FastAPI.",
         {"Generative AI", "RAG", "LangChain", "Python", "FastAPI"}),
        ("Data Engineer proficient in PySpark, Apache Kafka, Airflow, Snowflake, and GCP BigQuery.",
         {"Apache Spark", "Apache Kafka", "Apache Airflow", "Snowflake", "GCP"}),
        ("Cybersecurity Analyst experienced in SIEM, Splunk, VAPT, and IAM.",
         {"Cybersecurity", "SIEM", "Penetration Testing", "IAM"}),
        ("Full Stack Developer using Node.js, Next.js, MongoDB, Redis, and Git.",
         {"Node.js", "Next.js", "MongoDB", "Redis", "Git"}),
        ("QA Automation Engineer with Selenium, Java, Agile Scrum, and Jira.",
         {"Selenium", "Java", "Agile"}),
        ("NLP Engineer working on Deep Learning, TensorFlow, Computer Vision, and LLMOps.",
         {"Natural Language Processing", "Deep Learning", "TensorFlow", "Computer Vision", "LLMOps"}),
        ("Senior C++ and C# developer working on .NET Core and Oracle Database.",
         {"C++", "C#", ".NET", "Oracle Database"}),
    ]
    tp = fp = fn = 0
    for text, expected in gold:
        pred = set(extract_skills_from_text(text, matchers))
        tp += len(pred & expected)
        fp += len(pred - expected)
        fn += len(expected - pred)
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return {
        "benchmark_samples": len(gold),
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
    }


def main() -> None:
    esco_lookup = load_esco_lookup()
    matchers = compile_lexicon_matchers()

    # 1. Build skill_taxonomy_mapping.csv covering curated lexicon + ESCO mapping
    tax_rows = []
    lexicon_ids: Dict[str, Tuple[str, str, str]] = {}
    for canon, (domain, aliases) in TECH_SKILL_LEXICON.items():
        norm = normalize_skill_text(canon)
        if norm in esco_lookup:
            esco_id, esco_pref = esco_lookup[norm]
            src = "esco"
        else:
            esco_id = f"CUSTOM:{re.sub(r'[^a-z0-9]+', '_', canon.lower()).strip('_')}"
            esco_pref = canon
            src = "custom_tech_taxonomy"
        lexicon_ids[canon] = (esco_id, esco_pref, src)
        tax_rows.append({
            "canonical_skill_id": esco_id,
            "skill_name": canon,
            "esco_preferred_label": esco_pref if src == "esco" else "",
            "taxonomy_source": src,
            "domain": domain,
            "aliases": "; ".join(aliases),
        })
    tax_df = pd.DataFrame(tax_rows)

    # 2. Extract skills from privacy-safe jobDescription across all 32,438 tech jobs
    jobs = pd.read_csv(REDACTED_JOBS, usecols=["jobId", "jobDescription", "role_category", "primary_city"], low_memory=False)
    extracted_rows = []
    for jid, desc in zip(jobs["jobId"], jobs["jobDescription"]):
        found = extract_skills_from_text(desc, matchers)
        jid_str = str(jid).strip()
        for canon in found:
            cid, _, src = lexicon_ids[canon]
            domain = TECH_SKILL_LEXICON[canon][0]
            extracted_rows.append({
                "job_id": jid_str,
                "extracted_skill": canon,
                "canonical_skill_id": cid,
                "taxonomy_source": src,
                "domain": domain,
            })

    ext_df = pd.DataFrame(extracted_rows).drop_duplicates(subset=["job_id", "canonical_skill_id"])

    # 3. Classify all skills in skills_normalized.csv with domain & export unmatched skills
    sn = pd.read_csv(SKILLS_NORM, low_memory=False)
    sn["domain"] = sn["canonical_skill_name"].map(classify_domain)
    sn.to_csv(SKILLS_NORM, index=False)

    unmatched = sn[sn["normalization_source"] != "esco"].sort_values("job_count", ascending=False)[
        ["canonical_skill_id", "canonical_skill_name", "domain", "job_count", "demand_pct"]
    ]

    OUT_TAXONOMY.parent.mkdir(parents=True, exist_ok=True)
    OUT_EXTRACTED.parent.mkdir(parents=True, exist_ok=True)
    tax_df.to_csv(OUT_TAXONOMY, index=False)
    ext_df.to_csv(OUT_EXTRACTED, index=False)
    unmatched.to_csv(OUT_UNMATCHED, index=False)

    # 4. Evaluate on controlled gold benchmark
    eval_res = evaluate_on_gold_sample(matchers)
    esco_ext_pct = round((ext_df["taxonomy_source"] == "esco").mean() * 100, 2) if not ext_df.empty else 0.0
    jobs_with_ext = int(ext_df["job_id"].nunique()) if not ext_df.empty else 0

    report = f"""# SkillPulse — NLP Skill Extraction & ESCO Evaluation Report

**Script:** `scripts/extract_skills_nlp.py`  
**Input:** `data/interim/pii_redacted/tech_jobs_cleaned_redacted.csv` (32,438 privacy-safe job descriptions)  
**Matcher Architecture:** Compiled word-boundary multiword phrase matching + alias normalization + ESCO v1.1.1 lookup (`98,319` labels) + custom emerging-tech taxonomy (`RAG`, `LLMOps`, `LangChain`, `Kubernetes`, `FastAPI`, etc.).  
*(Note: `spaCy` is not installed in the current environment; deterministic compiled boundary regex matching avoids unapproved installs while remaining 100% reproducible.)*

## 1. Extraction & Taxonomy Coverage Results
- **Curated technical lexicon size:** {len(tax_df)} skills across {tax_df['domain'].nunique()} technical domains
- **Lexicon ESCO v1.1.1 direct matches:** {int((tax_df['taxonomy_source'] == 'esco').sum())} / {len(tax_df)} ({(tax_df['taxonomy_source'] == 'esco').mean()*100:.1f}%); remaining {int((tax_df['taxonomy_source'] != 'esco').sum())} preserved in `custom_tech_taxonomy`
- **Job descriptions with ≥1 extracted technical skill:** {jobs_with_ext:,} / {len(jobs):,} ({jobs_with_ext/len(jobs)*100:.2f}%)
- **Total deduplicated `(job_id, canonical_skill_id)` mentions extracted from `jobDescription`:** {len(ext_df):,}
- **ESCO coverage among extracted JD mentions:** {esco_ext_pct}%
- **Unmatched non-ESCO canonical skills preserved in `unmatched_skills.csv`:** {len(unmatched):,}

## 2. Controlled Gold-Standard Benchmark Evaluation ({eval_res['benchmark_samples']} Labelled Job Descriptions)

| Metric | Observed Score |
|---|---:|
| True Positives (TP) | {eval_res['true_positives']} |
| False Positives (FP) | {eval_res['false_positives']} |
| False Negatives (FN) | {eval_res['false_negatives']} |
| **Precision** | **{eval_res['precision']:.4f}** |
| **Recall** | **{eval_res['recall']:.4f}** |
| **F1 Score** | **{eval_res['f1_score']:.4f}** |

> **Honest Scope Caveat:** This benchmark measures exact-match behavior on 12 representative technology descriptions. Real-world Naukri descriptions include noisy HR boilerplate, abbreviations, and non-IT phrasing; full manual annotation of a larger random sample (200+ postings) is recommended as future academic validation.
"""
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(f"NLP extraction complete: {len(ext_df):,} mentions across {jobs_with_ext:,} jobs; gold F1={eval_res['f1_score']:.4f}")


if __name__ == "__main__":
    main()
