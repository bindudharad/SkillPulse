import { useEffect, useState } from "react";
import { ShieldAlert, CalendarClock, CheckCircle2 } from "lucide-react";
import { fetchForecastStatus } from "../api/client";
import PageHeader from "../components/layout/PageHeader";
import MetricCard from "../components/cards/MetricCard";
import Loading from "../components/common/Loading";
import ErrorState from "../components/common/ErrorState";

export default function Forecasting() {
  const [status, setStatus] = useState(null);
  const [selectedSkill, setSelectedSkill] = useState("Python");
  const [horizon, setHorizon] = useState("6");
  const [confidence, setConfidence] = useState("95");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchForecastStatus()
      .then(setStatus)
      .catch((err) => setError(err?.response?.data?.error || err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Loading />;
  if (error) return <ErrorState message={error} />;
  if (!status) return null;

  const progressPct = Math.min(100, Math.round((status.observations_available / Math.max(status.required_observations, 1)) * 100));

  return (
    <div className="page-stack">
      <PageHeader
        kicker="Time-Series Intelligence"
        title="Future Skill Demand Intelligence"
        description="Scientifically validated SARIMAX forecasting module with strict longitudinal history enforcement."
        badge="Backend Gate: /api/forecast/status"
      />

      <div className="filter-bar no-print">
        <div className="filter-field">
          <label htmlFor="fc-skill">Target Skill</label>
          <select id="fc-skill" className="neu-select" value={selectedSkill} onChange={(e) => setSelectedSkill(e.target.value)}>
            {["Python", "SQL", "AWS", "CI/CD", "Kubernetes", "Machine Learning"].map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>
        <div className="filter-field">
          <label htmlFor="fc-horizon">Forecast Horizon</label>
          <select id="fc-horizon" className="neu-select" value={horizon} onChange={(e) => setHorizon(e.target.value)}>
            <option value="3">3 Months</option>
            <option value="6">6 Months</option>
            <option value="12">12 Months</option>
          </select>
        </div>
        <div className="filter-field">
          <label htmlFor="fc-conf">Confidence Interval</label>
          <select id="fc-conf" className="neu-select" value={confidence} onChange={(e) => setConfidence(e.target.value)}>
            <option value="80">80%</option>
            <option value="95">95%</option>
          </select>
        </div>
      </div>

      <article className="neu-card" style={{ borderLeft: "5px solid var(--amber)" }}>
        <div style={{ display: "flex", alignItems: "flex-start", gap: 16 }}>
          <div className="metric-icon" style={{ color: "var(--amber)" }}>
            <ShieldAlert size={20} />
          </div>
          <div style={{ flex: 1 }}>
            <h2 style={{ fontSize: 22, marginBottom: 8 }}>
              Forecasting is currently unavailable because sufficient consistent historical data is not available.
            </h2>
            <p style={{ margin: "0 0 14px", color: "var(--muted)", lineHeight: 1.7 }}>
              More consistent monthly job-market observations are required before a reliable forecast can be generated.
              SkillPulse refuses to fabricate historical months or render simulated predictions for <strong>{selectedSkill}</strong> ({horizon}-month horizon, {confidence}% CI).
            </p>
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: 12, color: "var(--ink-soft)", fontWeight: 700 }}>
              <span>Longitudinal History Progress</span>
              <span>{status.observations_available} / {status.required_observations} monthly observations ({progressPct}%)</span>
            </div>
            <div className="progress-track">
              <div className="progress-fill" style={{ width: `${progressPct}%` }} />
            </div>
          </div>
        </div>
      </article>

      <section className="kpi-grid">
        <MetricCard title="Forecast Status" value={status.available ? "Active" : "Disabled"} hint={status.reason} icon={ShieldAlert} accentColor="var(--amber)" />
        <MetricCard title="Observed Snapshots" value={status.observations_available} hint={status.available_snapshot_dates?.join(" · ")} icon={CalendarClock} />
        <MetricCard title="Required History" value={`${status.required_observations} months`} hint="Minimum for seasonal SARIMAX" icon={CheckCircle2} accentColor="var(--violet)" />
        <MetricCard title="Planned Metrics" value="MAE & RMSE" hint="Chronological rolling-origin CV" icon={CheckCircle2} accentColor="var(--mint)" />
      </section>
    </div>
  );
}
