import { useEffect, useState, useCallback } from "react";
import { Layers, Sparkles, Cpu, ShieldCheck } from "lucide-react";
import { ScatterChart, Scatter, XAxis, YAxis, ZAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from "recharts";
import { fetchClusters } from "../api/client";
import PageHeader from "../components/layout/PageHeader";
import MetricCard from "../components/cards/MetricCard";
import Loading from "../components/common/Loading";
import ErrorState from "../components/common/ErrorState";
import EmptyState from "../components/common/EmptyState";

const CLUSTER_COLORS = ["#547bf3", "#8d79ed", "#62cbb8", "#7c9aff", "#d18b78", "#d99b43"];

export default function Clustering() {
  const [data, setData] = useState(null);
  const [selectedCluster, setSelectedCluster] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(() => {
    setLoading(true);
    setError("");
    fetchClusters(selectedCluster !== "" ? { cluster_id: selectedCluster } : {})
      .then(setData)
      .catch((err) => setError(err?.response?.data?.error || err.message))
      .finally(() => setLoading(false));
  }, [selectedCluster]);

  useEffect(() => {
    load();
  }, [load]);

  if (loading) return <Loading />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!data || !data.available) return <EmptyState message="Trained K-Means model outputs are not yet available." />;

  const grouped = {};
  (data.assignments || []).forEach((s) => {
    if (!grouped[s.cluster_id]) grouped[s.cluster_id] = { label: s.cluster_label, points: [] };
    grouped[s.cluster_id].points.push(s);
  });

  return (
    <div className="page-stack">
      <PageHeader
        kicker="Trained ML Pipeline · /api/ml/skill-clusters"
        title="Discover Skill Groups"
        description={`Fitted scikit-learn K-Means Pipeline (K=2..10 evaluated, random_state=${data.metadata?.random_state ?? 42}) across ${data.eligible_skills_clustered?.toLocaleString()} deduplicated canonical skills.`}
        badge={`Selected K = ${data.selected_k} · Silhouette = ${data.silhouette_score} · ARI = ${data.stability_ari_mean}`}
      />

      <section className="kpi-grid">
        <MetricCard title="Optimal Clusters (K)" value={data.selected_k} hint={`Inertia: ${data.inertia?.toLocaleString()}`} icon={Layers} />
        <MetricCard title="Silhouette Score" value={data.silhouette_score} hint="Evaluated over K = 2..10" icon={Sparkles} accentColor="var(--violet)" />
        <MetricCard title="Multi-Seed Stability" value={data.stability_ari_mean} hint="Mean Adjusted Rand Index (4 seeds)" icon={ShieldCheck} accentColor="var(--mint)" />
        <MetricCard title="Skills Clustered" value={data.eligible_skills_clustered?.toLocaleString()} hint={data.pipeline_loaded_from_disk ? "Saved .joblib verified on disk" : "Cached assignments"} icon={Cpu} />
      </section>

      <article className="neu-card">
        <div className="card-head">
          <div>
            <div className="card-title">Interactive Skill Cluster Visualization</div>
            <div className="card-sub">Role Breadth (x) vs Demand Share % (y) · Bubble size proportional to unique job postings</div>
          </div>
          {selectedCluster !== "" && (
            <button type="button" className="secondary-btn" onClick={() => setSelectedCluster("")}>
              Show All Clusters
            </button>
          )}
        </div>
        <ResponsiveContainer width="100%" height={370}>
          <ScatterChart margin={{ top: 14, right: 24, bottom: 16, left: 10 }}>
            <CartesianGrid strokeDasharray="4 6" stroke="#d5dce7" />
            <XAxis type="number" dataKey="role_breadth" name="Role Breadth" unit=" roles" tick={{ fontSize: 12, fill: "#778397" }} />
            <YAxis type="number" dataKey="demand_pct" name="Demand Share" unit="%" tick={{ fontSize: 12, fill: "#778397" }} />
            <ZAxis type="number" dataKey="job_count" range={[45, 420]} name="Job Postings" />
            <Tooltip contentStyle={{ background: "#f4f7fc", border: "1px solid #d5dce7", borderRadius: 12 }} />
            <Legend />
            {Object.entries(grouped).map(([cid, grp], idx) => (
              <Scatter key={cid} name={grp.label} data={grp.points} fill={CLUSTER_COLORS[idx % CLUSTER_COLORS.length]} />
            ))}
          </ScatterChart>
        </ResponsiveContainer>
      </article>

      <article className="neu-card">
        <div className="card-head">
          <div>
            <div className="card-title">Cluster Profiles & Representative Skills</div>
            <div className="card-sub">Click any cluster row to filter the scatter plot and assignments table below</div>
          </div>
        </div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr><th>Cluster</th><th>Descriptive Label</th><th>Skills</th><th>Avg Demand %</th><th>Role Cov %</th><th>Median LPA (n)</th><th>Top Representative Skills</th></tr>
            </thead>
            <tbody>
              {(data.cluster_profiles || []).map((c) => (
                <tr
                  key={c.cluster_id}
                  style={{ cursor: "pointer", background: selectedCluster === String(c.cluster_id) ? "rgba(84,123,243,0.1)" : undefined }}
                  onClick={() => setSelectedCluster(selectedCluster === String(c.cluster_id) ? "" : String(c.cluster_id))}
                >
                  <td><strong>C{c.cluster_id}</strong></td>
                  <td><strong>{c.cluster_label}</strong></td>
                  <td>{c.skill_count}</td>
                  <td>{c.avg_demand_pct}%</td>
                  <td>{c.avg_role_coverage_pct}%</td>
                  <td>{c.median_salary_lpa != null ? `₹${c.median_salary_lpa} (${c.skills_with_reliable_salary})` : "N/A"}</td>
                  <td style={{ fontSize: 12, color: "var(--muted)" }}>{c.representative_skills}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </article>

      <article className="neu-card">
        <div className="card-head">
          <div>
            <div className="card-title">Skill-to-Cluster Assignments (Top 30 Shown)</div>
            <div className="card-sub">Model trained at {data.metadata?.training_timestamp_utc} · Features: {(data.metadata?.feature_columns || []).join(", ")}</div>
          </div>
        </div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr><th>Skill</th><th>Domain</th><th>Cluster</th><th>Postings</th><th>Demand %</th><th>Roles</th><th>Cities</th><th>Median LPA</th></tr>
            </thead>
            <tbody>
              {(data.assignments || []).slice(0, 30).map((s) => (
                <tr key={s.canonical_skill_id}>
                  <td><strong>{s.skill}</strong></td>
                  <td>{s.domain}</td>
                  <td>C{s.cluster_id}: {s.cluster_label}</td>
                  <td>{s.job_count.toLocaleString()}</td>
                  <td>{s.demand_pct}%</td>
                  <td>{s.role_breadth}</td>
                  <td>{s.city_breadth}</td>
                  <td>{s.median_salary_lpa != null ? `₹${s.median_salary_lpa}` : "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </article>
    </div>
  );
}
