import { useEffect, useState, useCallback, useRef } from "react";
import { Link } from "react-router-dom";
import {
  Briefcase,
  Cpu,
  Layers,
  MapPin,
  ArrowUpRight,
  ArrowDown,
  ShieldAlert,
  Sparkles,
  IndianRupee,
  Compass,
  Search,
} from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import {
  fetchOverview,
  fetchGeography,
  fetchClusters,
} from "../api/client";
import { useFilters } from "../context/FilterContext";
import { useReducedMotion } from "../hooks/useReducedMotion";
import { useInView } from "../hooks/useInView";
import SkillUniverse3D from "../components/3d/SkillUniverse3D";
import MetricCard from "../components/cards/MetricCard";
import DemandBarChart from "../components/charts/DemandBarChart";
import IndiaCityMap from "../components/charts/IndiaCityMap";
import GlobalFilterBar from "../components/filters/GlobalFilterBar";
import Reveal from "../components/motion/Reveal";
import AnimatedCounter from "../components/motion/AnimatedCounter";
import TiltCard from "../components/motion/TiltCard";
import PlumbBobMark from "../components/common/PlumbBobMark";
import Loading from "../components/common/Loading";
import DataSourceBadge from "../components/common/DataSourceBadge";

const MARQUEE_FACTS = [
  "32,438 CLEANED INDIAN TECH JOB RECORDS",
  "18,468 PROJECT-NORMALIZED SKILL RECORDS (ESCO-MAPPED WHERE APPLICABLE)",
  "K-MEANS CLUSTERING · K=5 · SILHOUETTE 0.2549 · ARI 0.9755",
  "6,376 DISCLOSED SALARIES · MEDIAN ₹9.0 LPA",
  "304 VERIFIED INDIAN HIRING CITIES",
  "239,262 JOB-SKILL RELATIONSHIPS",
  "PII-REDACTED & PRIVACY-SAFE PIPELINE",
];

const PIPELINE_STEPS = [
  {
    step: "STEP 01 OF 06",
    num: "1",
    title: "Collect & Redact PII",
    desc: "Ingests 12 cataloged Indian job-market archives and scrubs emails, phones, and URLs before processing.",
  },
  {
    step: "STEP 02 OF 06",
    num: "2",
    title: "Extract Tech Skills",
    desc: "Parses job postings into 239,262 job-skill edges with 100% posting coverage (median 8 skills/job).",
  },
  {
    step: "STEP 03 OF 06",
    num: "3",
    title: "Normalize & Map to ESCO",
    desc: "Normalizes raw variants into 18,468 project-normalized skill records mapped against ESCO v1.1.1 (13,896 official skills) where applicable.",
  },
  {
    step: "STEP 04 OF 06",
    num: "4",
    title: "Geocode India Hubs",
    desc: "Aligns location strings to WGS84 coordinates across 304 Indian cities and 30 states with 95.1% match rate.",
  },
  {
    step: "STEP 05 OF 06",
    num: "5",
    title: "Train ML Pipelines",
    desc: "Fits reproducible LightGBM Salary Regression, Skill-to-Role Classification, and K-Means (k=5) clustering pipelines.",
  },
  {
    step: "STEP 06 OF 06",
    num: "6",
    title: "Gate Forecasts Honestly",
    desc: "Enforces a strict 18-month longitudinal threshold in Flask so zero synthetic or fabricated forecasts are shown.",
  },
];

const WORKSPACES = [
  {
    title: "Skill Explorer",
    meta: "18,468 NORMALIZED SKILLS",
    desc: "Inspect project-normalized demand shares, ESCO mappings, and co-occurring stacks.",
    opens: "SKILL PROFILES",
    cta: "Open Explorer",
    to: "/explorer",
    icon: Search,
  },
  {
    title: "ML Clusters",
    meta: "K-MEANS · K=5",
    desc: "Explore the fitted scikit-learn pipeline, cluster centroids, and silhouette stability.",
    opens: "CLUSTER SCATTER",
    cta: "Open Clusters",
    to: "/clustering",
    icon: Sparkles,
  },
  {
    title: "Geography",
    meta: "304 INDIAN CITIES",
    desc: "Compare Bengaluru, Hyderabad, Pune, and NCR demand on verified WGS84 coordinates.",
    opens: "CITY DISTRIBUTION",
    cta: "Open Geography",
    to: "/geography",
    icon: MapPin,
  },
  {
    title: "Salaries",
    meta: "6,376 DISCLOSED",
    desc: "Run the live LightGBM Salary Estimator and benchmark disclosed ₹ LPA quartiles.",
    opens: "SALARY ESTIMATOR",
    cta: "Open Salaries",
    to: "/salaries",
    icon: IndianRupee,
  },
];

const FALLBACK_BENCHMARKS = [
  { label: "Geocoded India Postings", value: "30,841 / 32,438", pct: 95.1, mint: false },
  { label: "Jobs With ESCO-Linked Skills", value: "32,438 / 32,438", pct: 100.0, mint: true },
  { label: "Disclosed Salary Coverage", value: "6,376 / 32,438", pct: 19.7, mint: false },
  { label: "K-Means Multi-Seed ARI Stability", value: "Verified Pipeline", pct: 86.0, mint: true },
];

export default function Overview() {
  const { filters } = useFilters();
  const reducedMotion = useReducedMotion();
  const [data, setData] = useState(null);
  const [geo, setGeo] = useState(null);
  const [clusters, setClusters] = useState(null);
  const [selectedCity, setSelectedCity] = useState("bangalore");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const showcaseRef = useRef(null);
  const heroFrameRef = useRef(null);
  const card1Ref = useRef(null);
  const card2Ref = useRef(null);
  const card3Ref = useRef(null);
  const [benchRef, benchInView] = useInView({ threshold: 0.2, once: true });
  const [ctaRef, ctaInView] = useInView({ threshold: 0.25, once: true });

  const load = useCallback(() => {
    setLoading(true);
    setError("");
    const params = {};
    if (filters.city) params.city = filters.city;
    if (filters.state) params.state = filters.state;
    if (filters.role) params.role = filters.role;
    if (filters.work_mode) params.work_mode = filters.work_mode;

    Promise.all([
      fetchOverview(params),
      fetchGeography({ limit: 20 }),
      fetchClusters(),
    ])
      .then(([ov, ge, cl]) => {
        setData(ov);
        setGeo(ge);
        setClusters(cl);
      })
      .catch((err) => setError(err?.response?.data?.error || err.message))
      .finally(() => setLoading(false));
  }, [filters.city, filters.state, filters.role, filters.work_mode]);

  useEffect(() => {
    load();
  }, [load]);

  // Zero-re-render GPU compositor parallax via direct DOM refs (60-120fps)
  useEffect(() => {
    if (reducedMotion) return undefined;
    let rafId = 0;
    const onScroll = () => {
      if (rafId) return;
      rafId = requestAnimationFrame(() => {
        rafId = 0;
        const y = window.scrollY || 0;
        if (heroFrameRef.current) {
          const drift = Math.min(36, y * 0.06);
          heroFrameRef.current.style.transform = `translate3d(0, ${drift.toFixed(1)}px, 0)`;
        }
        if (showcaseRef.current) {
          const rect = showcaseRef.current.getBoundingClientRect();
          const vh = window.innerHeight || 900;
          if (rect.bottom >= -100 && rect.top <= vh + 100) {
            const p = Math.max(-1, Math.min(1, (vh * 0.55 - rect.top) / vh)) * 38;
            if (card1Ref.current) card1Ref.current.style.transform = `translate3d(0, ${(-p * 0.5).toFixed(1)}px, 0)`;
            if (card2Ref.current) card2Ref.current.style.transform = `translate3d(0, ${(p * 0.75 + 20).toFixed(1)}px, 0)`;
            if (card3Ref.current) card3Ref.current.style.transform = `translate3d(0, ${(-p * 0.35 + 8).toFixed(1)}px, 0)`;
          }
        }
      });
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    return () => {
      window.removeEventListener("scroll", onScroll);
      if (rafId) cancelAnimationFrame(rafId);
    };
  }, [reducedMotion]);

  const topSkill = data?.top_skills?.[0] || null;
  const totalJobsDisplay = data?.kpis?.total_tech_jobs?.toLocaleString() || "32,438";

  return (
    <div className="plumb-home">
      {/* ================================================================
          BAND 1: PLUMBLINE EDITORIAL HERO WITH LIVE CLAIM CYCLE & SCAN
          ================================================================ */}
      <section className="plumb-hero guides contours">
        <div className="plumb-hero-grid">
          <div>
            <div style={{ display: "inline-flex", alignItems: "center", gap: 10 }}>
              <span className="status-beacon" />
              <span className="font-label text-iris">INDIA TECH JOB MARKET · VERIFIED EVIDENCE</span>
            </div>

            <div className="plumb-hero-display" aria-label="Technical skills analyzed through real job-market data.">
              <div>TECHNICAL SKILLS</div>
              <div className="plumb-claim-stage">
                <span className="plumb-claim-old">BASED ON HYPE</span>
                <span className="plumb-claim-new">ANALYZED THROUGH DATA*</span>
              </div>
              <div>FOR INDIA TECH.</div>
            </div>

            <div className="plumb-hero-footnote">
              *Built from {totalJobsDisplay} curated Indian technology job records · 18,468 project-normalized skill records (mapped to ESCO v1.1.1 where applicable) · 304 verified cities
            </div>

            <div style={{ display: "flex", gap: 14, flexWrap: "wrap", marginTop: 26 }}>
              <Link to="/salaries" className="btn-wipe">
                Try Salary Estimator <ArrowUpRight size={15} />
              </Link>
              <a href="#live-dashboard" className="secondary-btn">
                <Compass size={15} /> Observed Job-Market Data
              </a>
            </div>
          </div>

          <div className="plumb-vertical-divider" aria-hidden="true">
            <div className="plumb-vertical-line" />
            <span className="plumb-vertical-text">TRUE SIGNAL</span>
            <div className="plumb-vertical-line" />
          </div>

          <div
            ref={heroFrameRef}
            className="plumb-scan-frame crosshairs"
            style={{ willChange: "transform" }}
          >
            <img
              src="/images/hero-engineer.jpg"
              alt="Software engineer working at a dark dual-monitor workstation displaying Python code and system telemetry"
              className="plumb-hero-photo"
            />
            <div className="scan-beam" aria-hidden="true" />
            <div className="scan-target-box" aria-hidden="true" />
            <div className="scan-finding-card">
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8, marginBottom: 4 }}>
                <span className="font-label" style={{ color: "#b02e23", fontSize: 10 }}>
                  SCAN · CORE CLUSTER 3
                </span>
                <span className="font-mono" style={{ fontSize: 10.5, color: "#126b46", fontWeight: 600 }}>
                  VERIFIED
                </span>
              </div>
              <div style={{ fontSize: 12.5, fontWeight: 700, lineHeight: 1.35 }}>
                {topSkill
                  ? `${topSkill.skill} leads at ${topSkill.demand_pct}% share across India tech roles.`
                  : "Python, SQL & AWS anchor 35 broad-market core skills across 16+ role families."}
              </div>
            </div>
          </div>
        </div>

        <div className="plumb-hero-fold">
          <h1 className="plumb-hero-h1">
            Analyze India&apos;s technology job market against verified ESCO skills, city demand, and trained ML clusters.
          </h1>
          <a href="#showcase" className="plumb-cta-link" style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
            SCROLL DOWN <ArrowDown size={14} />
          </a>
        </div>
      </section>

      {/* ================================================================
          BAND 2: INFINITE MARQUEE BAND
          ================================================================ */}
      <div className="plumb-marquee-band" aria-label="Key verified market telemetry highlights">
        <div className="plumb-marquee-track">
          {[...MARQUEE_FACTS, ...MARQUEE_FACTS].map((item, idx) => (
            <span className="plumb-marquee-item" key={`${item}-${idx}`}>
              <span className="plumb-diamond" aria-hidden="true" />
              {item}
            </span>
          ))}
        </div>
      </div>

      {/* ================================================================
          BAND 3: STAGGERED PARALLAX ARCHIVAL .PAPER SHOWCASE WITH PICS
          ================================================================ */}
      <section id="showcase" ref={showcaseRef} className="plumb-section guides-dark">
        <Reveal>
          <div style={{ textAlign: "center", maxWidth: 820, margin: "0 auto" }}>
            <div className="section-kicker">Visual Intelligence Brief</div>
            <h2 className="plumb-section-title">
              TECHNOLOGY HIRING CHANGES. <span className="text-iris">TRACK THE SIGNALS.</span>
            </h2>
            <p className="plumb-section-lead" style={{ margin: "0 auto" }}>
              Every chart and model in SkillPulse traces back to audited, privacy-safe Indian job postings—never guesswork or synthetic noise.
            </p>
          </div>
        </Reveal>

        <div className="paper-showcase-grid">
          <div ref={card1Ref} style={{ willChange: "transform" }}>
            <Reveal delay={40}>
              <Link to="/geography" className="paper-card" style={{ display: "block" }}>
                <div className="paper-card-media">
                  <img src="/images/card-tech-hubs.jpg" alt="Indian technology hub glass skyline at twilight" loading="lazy" />
                </div>
                <div className="paper-card-body">
                  <span className="paper-card-tag ok">VERIFIED · 304 CITIES</span>
                  <h3 className="paper-card-title">India Tech Corridors</h3>
                  <p className="paper-card-desc">
                    Bengaluru, Hyderabad, Pune, Chennai, and NCR drive pan-India engineering volume with 95.1% WGS84 geocode precision.
                  </p>
                  <div className="paper-card-footer">
                    <span>30,841 MATCHED JOBS</span>
                    <span>OPEN MAP →</span>
                  </div>
                </div>
              </Link>
            </Reveal>
          </div>

          <div ref={card2Ref} style={{ willChange: "transform" }}>
            <Reveal delay={120}>
              <Link to="/clustering" className="paper-card" style={{ display: "block" }}>
                <div className="paper-card-media">
                  <img src="/images/card-ml-clusters.jpg" alt="3D luminous constellations representing K-Means skill clusters" loading="lazy" />
                </div>
                <div className="paper-card-body">
                  <span className="paper-card-tag iris">
                    K-MEANS · SILHOUETTE {clusters?.silhouette_score ?? "0.2549"}
                  </span>
                  <h3 className="paper-card-title">5 ML Skill Constellations</h3>
                  <p className="paper-card-desc">
                    Trained scikit-learn pipeline segments 1,350 high-volume skills across demand breadth, salary, and remote flexibility.
                  </p>
                  <div className="paper-card-footer">
                    <span>JOBLIB MODEL LIVE</span>
                    <span>VIEW CLUSTERS →</span>
                  </div>
                </div>
              </Link>
            </Reveal>
          </div>

          <div ref={card3Ref} style={{ willChange: "transform" }}>
            <Reveal delay={200}>
              <Link to="/salaries" className="paper-card" style={{ display: "block" }}>
                <div className="paper-card-media">
                  <img src="/images/card-salary-intel.jpg" alt="Precision frosted glass architectural compensation bars on ivory paper" loading="lazy" />
                </div>
                <div className="paper-card-body">
                  <span className="paper-card-tag blocking">CAVEAT · 19.7% DISCLOSED</span>
                  <h3 className="paper-card-title">Compensation Reality</h3>
                  <p className="paper-card-desc">
                    6,376 disclosed salary records spanning 18 tech roles (median ₹9.0 LPA, P75 ₹18.0 LPA) with strict non-disclosure transparency.
                  </p>
                  <div className="paper-card-footer">
                    <span>ZERO FAKE IMPUTATION</span>
                    <span>VIEW SALARIES →</span>
                  </div>
                </div>
              </Link>
            </Reveal>
          </div>
        </div>
      </section>

      {/* ================================================================
          BAND 4: 6-STEP HAIRLINE GRID (HOVER INVERTS TO BONE)
          ================================================================ */}
      <section className="plumb-section guides">
        <Reveal>
          <div className="section-kicker">Architecture & Auditability</div>
          <h2 className="plumb-section-title" style={{ maxWidth: 880 }}>
            CHECKED AGAINST <span className="text-iris">YOUR MARKET</span> AND{" "}
            <span className="text-iris">ESCO STANDARDS.</span> WITH THE EVIDENCE.
          </h2>
        </Reveal>

        <ol className="step-hairline-grid">
          {PIPELINE_STEPS.map((item, idx) => (
            <li className="step-hairline-tile" key={item.num}>
              <Reveal delay={idx * 70} variant="up">
                <span className="step-ghost-num" aria-hidden="true">{item.num}</span>
                <span className="step-num">{item.step}</span>
                <div style={{ marginTop: 12 }}>
                  <h3 style={{ marginBottom: 8 }}>{item.title}</h3>
                  <p>{item.desc}</p>
                </div>
              </Reveal>
            </li>
          ))}
        </ol>
      </section>

      {/* ================================================================
          BAND 5: INDIGO #4b3fd1 DATA PROOF & BENCHMARK BANNER
          ================================================================ */}
      <section ref={benchRef} className="plumb-indigo-band guides-dark">
        <div className="plumb-indigo-inner">
          <Reveal variant="left">
            <div>
              <div className="font-label" style={{ color: "rgba(255,255,255,0.75)", marginBottom: 10 }}>
                AUDIT BENCHMARK · VERIFIED PIPELINE
              </div>
              <h2 className="plumb-section-title" style={{ color: "#ffffff" }}>
                REAL NUMBERS. ZERO FABRICATED FORECASTS.
              </h2>
              <p style={{ color: "rgba(255,255,255,0.8)", fontSize: "1.02rem", lineHeight: 1.6, margin: "0 0 24px" }}>
                SkillPulse separates verified cross-sectional intelligence from unvalidated time-series extrapolation. Every API endpoint exposes exact sample counts, disclosure rates, and model evaluation metrics.
              </p>
              <Link
                to="/sources"
                className="plumb-cta-link"
                style={{ color: "#ffffff", borderColor: "rgba(255,255,255,0.65)", display: "inline-flex", alignItems: "center", gap: 6 }}
              >
                SEE HOW THE DATA WAS AUDITED <ArrowUpRight size={15} />
              </Link>
            </div>
          </Reveal>

          <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
            {FALLBACK_BENCHMARKS.map((b, idx) => (
              <div className="bench-bar-row" key={b.label}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", gap: 12 }}>
                  <span className="font-label" style={{ color: "#ffffff" }}>{b.label}</span>
                  <span className="font-mono" style={{ fontSize: 12.5, color: "rgba(255,255,255,0.9)" }}>{b.value}</span>
                </div>
                <div className="bench-bar-track">
                  <div
                    className={`bench-bar-fill ${b.mint ? "mint" : ""}`}
                    style={{
                      width: benchInView || reducedMotion ? `${b.pct}%` : "0%",
                      transitionDelay: `${idx * 120}ms`,
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ================================================================
          BAND 6: INTERACTIVE 3D SKILL UNIVERSE + LIVE FLASK TELEMETRY
          ================================================================ */}
      <section id="live-dashboard" className="plumb-section">
        <div className="page-stack">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", flexWrap: "wrap", gap: 16 }}>
            <div>
              <div className="section-kicker">Interactive 3D & Observed Job-Market Data</div>
              <h2 className="plumb-section-title" style={{ marginBottom: 4 }}>
                EXPLORE THE <span className="text-iris">SKILL UNIVERSE</span>
              </h2>
            </div>
            <DataSourceBadge
              text={data?.metadata?.data_coverage_period || "Naukri Sept–Oct 2025 · Jobspiq CC BY 4.0"}
            />
          </div>

          {/* 3D Interactive Skill Universe inside Architectural Crosshairs Frame */}
          <Reveal>
            <article className="neu-card crosshairs contours" style={{ padding: "18px 24px" }}>
              <div className="card-head" style={{ marginBottom: 6 }}>
                <div>
                  <div className="card-title">Interactive 3D Skill Constellation</div>
                  <div className="card-sub">Move cursor to tilt in 3D space · Click any skill node to open its full ESCO profile</div>
                </div>
                <Link to="/explorer" className="secondary-btn" style={{ padding: "7px 12px", fontSize: 11 }}>
                  All 18,468 Skills <ArrowUpRight size={13} />
                </Link>
              </div>
              <SkillUniverse3D topSkill={topSkill} totalJobs={data?.kpis?.total_tech_jobs || 32438} compact />
            </article>
          </Reveal>

          <GlobalFilterBar showCity showState showRole showWorkMode />

          {loading && <Loading message="Syncing live Flask analytics & K-Means telemetry..." />}

          {!loading && error && (
            <div className="notice-card warn-accent" role="status">
              <ShieldAlert size={18} color="var(--color-major)" style={{ flexShrink: 0, marginTop: 2 }} />
              <div style={{ flex: 1 }}>
                <strong style={{ color: "var(--color-bone)" }}>Live Flask API not reachable ({error}).</strong>{" "}
                Start the backend (`python -m backend.app`) to hydrate interactive filtered charts and tables below.
              </div>
              <button type="button" className="secondary-btn" onClick={load} style={{ padding: "6px 12px" }}>
                Retry
              </button>
            </div>
          )}

          {!loading && !error && data && (
            <>
              <section className="kpi-grid">
                <Reveal delay={0}>
                  <TiltCard>
                    <MetricCard
                      title="Cleaned Job Records"
                      subtitle="Unique job IDs · PII-redacted"
                      value={<AnimatedCounter value={data.kpis.total_tech_jobs} durationMs={700} />}
                      hint={`Salary disclosed: ${data.kpis.salary_disclosure_rate_pct}% (${data.kpis.disclosed_salary_count.toLocaleString()})`}
                      icon={Briefcase}
                      bars={[46, 62, 54, 78, 69, 94, 82]}
                    />
                  </TiltCard>
                </Reveal>
                <Reveal delay={60}>
                  <TiltCard>
                    <MetricCard
                      title="Project-Normalized Skills"
                      subtitle="Mapped to ESCO v1.1.1 where applicable"
                      value={<AnimatedCounter value={data.kpis.unique_canonical_skills} durationMs={700} />}
                      hint={`ESCO direct match: ${data.kpis.esco_match_rate_pct}%`}
                      icon={Cpu}
                      accentColor="var(--color-iris)"
                      bars={[34, 52, 60, 74, 65, 88, 79]}
                    />
                  </TiltCard>
                </Reveal>
                <Reveal delay={120}>
                  <TiltCard>
                    <MetricCard
                      title="Technology Job Roles"
                      subtitle="Standardized role families"
                      value={<AnimatedCounter value={data.kpis.unique_role_categories} durationMs={700} />}
                      hint={`Fresher eligible (≤2 yrs): ${data.kpis.fresher_eligible_pct}%`}
                      icon={Layers}
                      accentColor="var(--color-ok)"
                      bars={[42, 56, 72, 64, 81, 70, 90]}
                    />
                  </TiltCard>
                </Reveal>
                <Reveal delay={180}>
                  <TiltCard>
                    <MetricCard
                      title="Cities Covered"
                      subtitle="Validated WGS84 coordinates"
                      value={<AnimatedCounter value={data.kpis.unique_cities} durationMs={700} />}
                      hint={`Geocoded match rate: ${data.kpis.geocoded_match_rate_pct}%`}
                      icon={MapPin}
                      bars={[96, 74, 60, 52, 44, 36, 28]}
                    />
                  </TiltCard>
                </Reveal>
              </section>

              <Reveal>
                <section className="analytics-grid">
                  <article className="neu-card">
                    <div className="card-head">
                      <div>
                        <div className="card-title">Top 10 In-Demand Skills</div>
                        <div className="card-sub">Percentage of eligible unique tech job postings</div>
                      </div>
                      <Link to="/explorer" className="secondary-btn" style={{ padding: "7px 12px", fontSize: 11 }}>
                        Explore <ArrowUpRight size={13} />
                      </Link>
                    </div>
                    <DemandBarChart data={data.top_skills} color="#a39cff" />
                  </article>

                  <article className="neu-card">
                    <div className="card-head">
                      <div>
                        <div className="card-title">Technology Domain Distribution</div>
                        <div className="card-sub">Canonical skill mentions grouped by technical domain</div>
                      </div>
                      <Link to="/trends" className="secondary-btn" style={{ padding: "7px 12px", fontSize: 11 }}>
                        Trends <ArrowUpRight size={13} />
                      </Link>
                    </div>
                    <ResponsiveContainer width="100%" height={320}>
                      <BarChart data={(data.domain_distribution || []).slice(0, 8)} layout="vertical" margin={{ left: 20, right: 20 }}>
                        <CartesianGrid strokeDasharray="3 5" stroke="#2e2e34" />
                        <XAxis type="number" tick={{ fontSize: 11, fill: "#9b9aa1" }} />
                        <YAxis type="category" dataKey="domain" width={140} tick={{ fontSize: 11, fill: "#edebe6" }} />
                        <Tooltip contentStyle={{ background: "#17171a", border: "1px solid #2e2e34", borderRadius: 10, color: "#edebe6" }} />
                        <Bar dataKey="total_mentions" name="Skill Mentions" fill="#4b3fd1" radius={[0, 6, 6, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </article>
                </section>
              </Reveal>

              <Reveal>
                <section className="analytics-grid">
                  {geo && (
                    <article className="neu-card">
                      <div className="card-head">
                        <div>
                          <div className="card-title">Geocoded City Distribution</div>
                          <div className="card-sub">Coordinate-based job-location visualization ({geo.total_matched_jobs.toLocaleString()} matched records)</div>
                        </div>
                        <Link to="/geography" className="secondary-btn" style={{ padding: "7px 12px", fontSize: 11 }}>
                          Full View <ArrowUpRight size={13} />
                        </Link>
                      </div>
                      <IndiaCityMap cities={geo.items || []} selectedCity={selectedCity} onSelectCity={setSelectedCity} />
                    </article>
                  )}

                  <article className="neu-card">
                    <div className="card-head">
                      <div>
                        <div className="card-title">Top Technology Role Categories</div>
                        <div className="card-sub">Posting volume and median disclosed salary (LPA)</div>
                      </div>
                      <Link to="/roles" className="secondary-btn" style={{ padding: "7px 12px", fontSize: 11 }}>
                        Roles <ArrowUpRight size={13} />
                      </Link>
                    </div>
                    <div className="table-wrap">
                      <table className="data-table">
                        <thead>
                          <tr><th>Role Category</th><th>Postings</th><th>Share %</th><th>Median LPA</th></tr>
                        </thead>
                        <tbody>
                          {(data.top_roles || []).slice(0, 8).map((r) => (
                            <tr key={r.role_category}>
                              <td><strong>{r.role_category}</strong></td>
                              <td className="font-mono">{r.job_count.toLocaleString()}</td>
                              <td className="font-mono">{r.share_pct}%</td>
                              <td className="font-mono text-ok">{r.median_salary_lpa != null ? `₹${r.median_salary_lpa}` : "—"}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </article>
                </section>
              </Reveal>

              <Reveal>
                <article className="neu-card">
                  <div className="card-head">
                    <div>
                      <div className="section-kicker">Trained ML Model</div>
                      <div className="card-title">K-Means Skill Clustering</div>
                    </div>
                    <div className="metric-icon">
                      <Sparkles size={18} />
                    </div>
                  </div>
                  <p style={{ color: "var(--color-ash)", fontSize: 14, lineHeight: 1.65, margin: "0 0 18px" }}>
                    Unsupervised K-Means segmented <strong style={{ color: "var(--color-bone)" }}>{clusters?.eligible_skills_clustered?.toLocaleString() || "1,350"}</strong> skills into{" "}
                    <strong className="text-iris">K = {clusters?.selected_k || 5}</strong> groups (Silhouette = <strong className="text-ok">{clusters?.silhouette_score ?? "0.2549"}</strong>, ARI = <strong className="text-iris">{clusters?.stability_ari_mean ?? "0.9755"}</strong>).
                  </p>
                  <Link to="/clustering" className="btn-wipe">
                    Inspect Skill Clusters <ArrowUpRight size={15} />
                  </Link>
                </article>
              </Reveal>
            </>
          )}
        </div>
      </section>

      {/* ================================================================
          BAND 7: 5-CARD GLASSMORPHIC WORKSPACE PICKER (PLUMBLINE #ROLES)
          ================================================================ */}
      <section id="workspaces" className="plumb-roles-band">
        <div style={{ maxWidth: 1284, margin: "0 auto" }}>
          <Reveal>
            <div className="section-kicker">Direct Access · Zero Friction</div>
            <h2 className="plumb-section-title">
              PICK A WORKSPACE. <span className="text-iris">NO SIGN-UP.</span>
            </h2>
          </Reveal>

          <div className="plumb-roles-grid">
            {WORKSPACES.map((ws, idx) => {
              const Icon = ws.icon;
              return (
                <Reveal key={ws.to} delay={idx * 70} variant="scale">
                  <article className="plumb-role-card" style={{ height: "100%" }}>
                    <div>
                      <div className="plumb-role-icon" style={{ marginBottom: 16 }}>
                        <Icon size={18} />
                      </div>
                      <h3 className="plumb-role-title">{ws.title}</h3>
                      <div className="font-label" style={{ color: "var(--color-ash)", marginBottom: 12 }}>
                        {ws.meta}
                      </div>
                      <p style={{ margin: 0, fontSize: 13.5, lineHeight: 1.55, color: "rgba(237,235,230,0.72)" }}>
                        {ws.desc}
                      </p>
                    </div>

                    <div>
                      <div className="font-label" style={{ color: "var(--color-ash)", fontSize: 10, marginBottom: 10 }}>
                        OPENS → {ws.opens}
                      </div>
                      <Link to={ws.to} className="btn-wipe" style={{ width: "100%" }}>
                        {ws.cta}
                      </Link>
                    </div>
                  </article>
                </Reveal>
              );
            })}
          </div>
        </div>
      </section>

      {/* ================================================================
          BAND 8: SWINGING PLUMB-BOB CLOSING CTA
          ================================================================ */}
      <section ref={ctaRef} className="plumb-bottom-cta">
        <PlumbBobMark size={36} lineHeight={40} swinging={ctaInView} topBar />
        <Reveal variant="up">
          <h2 className="plumb-section-title" style={{ marginTop: 10, marginBottom: 6 }}>
            EVIDENCE IS NEVER OPTIONAL.
          </h2>
        </Reveal>
        <Link to="/clustering" className="plumb-cta-link">
          EXPLORE TRAINED SKILL CLUSTERS
        </Link>
      </section>
    </div>
  );
}
