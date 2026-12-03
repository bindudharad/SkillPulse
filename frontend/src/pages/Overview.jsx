import { useEffect, useState, useCallback } from "react";
import { Link } from "react-router-dom";
import { Briefcase, Cpu, Layers, MapPin, ArrowUpRight, ShieldAlert, Sparkles } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import {
  fetchOverview,
  fetchGeography,
  fetchClusters,
  fetchForecastStatus,
} from "../api/client";
import { useFilters } from "../context/FilterContext";
import HeroSection from "../components/hero/HeroSection";
import MetricCard from "../components/cards/MetricCard";
import DemandBarChart from "../components/charts/DemandBarChart";
import IndiaCityMap from "../components/charts/IndiaCityMap";
import GlobalFilterBar from "../components/filters/GlobalFilterBar";
import Reveal from "../components/motion/Reveal";
import AnimatedCounter from "../components/motion/AnimatedCounter";
import TiltCard from "../components/motion/TiltCard";
import Loading from "../components/common/Loading";
import ErrorState from "../components/common/ErrorState";
import DataSourceBadge from "../components/common/DataSourceBadge";

export default function Overview() {
  const { filters } = useFilters();
  const [data, setData] = useState(null);
  const [geo, setGeo] = useState(null);
  const [clusters, setClusters] = useState(null);
  const [forecast, setForecast] = useState(null);
  const [selectedCity, setSelectedCity] = useState("bangalore");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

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
      fetchForecastStatus(),
    ])
      .then(([ov, ge, cl, fc]) => {
        setData(ov);
        setGeo(ge);
        setClusters(cl);
        setForecast(fc);
      })
      .catch((err) => setError(err?.response?.data?.error || err.message))
      .finally(() => setLoading(false));
  }, [filters.city, filters.state, filters.role, filters.work_mode]);

  useEffect(() => {
    load();
  }, [load]);

  const topSkill = data?.top_skills?.[0] || null;

  return (
    <div className="page-stack">
      <HeroSection topSkill={topSkill} totalJobs={data?.kpis?.total_tech_jobs} />

      <GlobalFilterBar showCity showState showRole showWorkMode />

      {loading && <Loading />}
      {error && <ErrorState message={error} onRetry={load} />}

      {!loading && !error && data && (
        <>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
            <div>
              <div className="section-kicker">Market Snapshot</div>
              <h2 style={{ fontSize: 26, letterSpacing: "-0.8px" }}>India Tech Market Overview</h2>
            </div>
            <DataSourceBadge text={data.metadata.data_coverage_period} />
          </div>

          <section className="kpi-grid">
            <Reveal delay={0}>
              <TiltCard>
                <MetricCard
                  title="Total Job Postings"
                  subtitle="Deduplicated & PII-redacted"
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
                  title="Unique Skills"
                  subtitle="Normalized & ESCO-mapped"
                  value={<AnimatedCounter value={data.kpis.unique_canonical_skills} durationMs={700} />}
                  hint={`ESCO direct match: ${data.kpis.esco_match_rate_pct}%`}
                  icon={Cpu}
                  accentColor="var(--violet)"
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
                  accentColor="var(--mint)"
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
                  <Link to="/explorer" className="secondary-btn" style={{ padding: "8px 12px", fontSize: 12 }}>
                    Explore Skills <ArrowUpRight size={14} />
                  </Link>
                </div>
                <DemandBarChart data={data.top_skills} color="#547bf3" />
              </article>

              <article className="neu-card">
                <div className="card-head">
                  <div>
                    <div className="card-title">Technology Domain Distribution</div>
                    <div className="card-sub">Canonical skill mentions grouped by technical domain</div>
                  </div>
                  <Link to="/trends" className="secondary-btn" style={{ padding: "8px 12px", fontSize: 12 }}>
                    Skill Trends <ArrowUpRight size={14} />
                  </Link>
                </div>
                <ResponsiveContainer width="100%" height={320}>
                  <BarChart data={(data.domain_distribution || []).slice(0, 8)} layout="vertical" margin={{ left: 20, right: 20 }}>
                    <CartesianGrid strokeDasharray="4 6" stroke="#d5dce7" />
                    <XAxis type="number" tick={{ fontSize: 12, fill: "#778397" }} />
                    <YAxis type="category" dataKey="domain" width={140} tick={{ fontSize: 11.5, fill: "#202b3b" }} />
                    <Tooltip contentStyle={{ background: "#f4f7fc", border: "1px solid #d5dce7", borderRadius: 12 }} />
                    <Bar dataKey="total_mentions" name="Skill Mentions" fill="#8d79ed" radius={[0, 8, 8, 0]} />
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
                      <div className="card-title">India Tech Hiring Map</div>
                      <div className="card-sub">Verified WGS84 coordinates ({geo.total_matched_jobs.toLocaleString()} matched postings)</div>
                    </div>
                    <Link to="/geography" className="secondary-btn" style={{ padding: "8px 12px", fontSize: 12 }}>
                      Full Map <ArrowUpRight size={14} />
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
                  <Link to="/roles" className="secondary-btn" style={{ padding: "8px 12px", fontSize: 12 }}>
                    Role Analysis <ArrowUpRight size={14} />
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
                          <td>{r.job_count.toLocaleString()}</td>
                          <td>{r.share_pct}%</td>
                          <td>{r.median_salary_lpa != null ? `₹${r.median_salary_lpa}` : "—"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </article>
            </section>
          </Reveal>

          <Reveal>
            <section className="analytics-grid">
              <article className="neu-card">
                <div className="card-head">
                  <div>
                    <div className="section-kicker">Machine Learning</div>
                    <div className="card-title">K-Means Skill Clustering & NLP</div>
                  </div>
                  <div className="metric-icon" style={{ color: "var(--violet)" }}>
                    <Sparkles size={18} />
                  </div>
                </div>
                <p style={{ color: "var(--muted)", fontSize: 13.5, lineHeight: 1.65, margin: "0 0 14px" }}>
                  Unsupervised K-Means segmented <strong>{clusters?.eligible_skills_clustered?.toLocaleString() || "1,350"}</strong> skills into{" "}
                  <strong>K = {clusters?.selected_k || 5}</strong> groups (Silhouette = <strong>{clusters?.silhouette_score || "0.2525"}</strong>).
                </p>
                <Link to="/clustering" className="primary-btn">
                  View Skill Clusters <ArrowUpRight size={15} />
                </Link>
              </article>

              <article className="neu-card" style={{ borderLeft: "4px solid var(--amber)" }}>
                <div className="card-head">
                  <div>
                    <div className="section-kicker">Forecasting Status</div>
                    <div className="card-title">SARIMAX Demand Forecasting</div>
                  </div>
                  <div className="metric-icon" style={{ color: "var(--amber)" }}>
                    <ShieldAlert size={18} />
                  </div>
                </div>
                <p style={{ color: "var(--muted)", fontSize: 13.5, lineHeight: 1.65, margin: "0 0 14px" }}>
                  <strong>Forecasting is currently unavailable.</strong> {forecast?.observations_available ?? 2} of{" "}
                  {forecast?.required_observations ?? 18} monthly snapshots collected.
                </p>
                <Link to="/forecasting" className="secondary-btn">
                  Readiness Details <ArrowUpRight size={15} />
                </Link>
              </article>
            </section>
          </Reveal>
        </>
      )}
    </div>
  );
}
