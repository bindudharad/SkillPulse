import { useEffect, useState, useCallback } from "react";
import { Info } from "lucide-react";
import { fetchSkillTrends, fetchEmergingSkills } from "../api/client";
import PageHeader from "../components/layout/PageHeader";
import SkillSelector from "../components/filters/SkillSelector";
import SkillTrendChart from "../components/charts/SkillTrendChart";
import Loading from "../components/common/Loading";
import ErrorState from "../components/common/ErrorState";

export default function SkillTrends() {
  const [trends, setTrends] = useState(null);
  const [emerging, setEmerging] = useState([]);
  const [selectedSkills, setSelectedSkills] = useState(["Python", "SQL", "AWS", "CI/CD"]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(() => {
    setLoading(true);
    setError("");
    Promise.all([fetchSkillTrends({ limit: 40 }), fetchEmergingSkills({ limit: 12 })])
      .then(([t, e]) => {
        setTrends(t);
        setEmerging(e.items || []);
      })
      .catch((err) => setError(err?.response?.data?.error || err.message))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleToggleSkill = (sk, maxSelected) => {
    setSelectedSkills((prev) => {
      if (prev.includes(sk)) return prev.length > 1 ? prev.filter((x) => x !== sk) : prev;
      if (prev.length >= maxSelected) return [...prev.slice(1), sk];
      return [...prev, sk];
    });
  };

  if (loading) return <Loading />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!trends) return null;

  const snapshots = trends.snapshot_comparison || [];
  const availableSkillNames = snapshots.slice(0, 20).map((s) => s.skill);

  return (
    <div className="page-stack">
      <PageHeader
        kicker="Snapshot Comparison"
        title="Technology Skill Trends"
        description="Compare multi-board skill demand shares across observed Jobspiq snapshots (30-day rolling windows)."
        badge={`Attribution: ${trends.benchmark_attribution}`}
      />

      <div className="notice-card warn-accent">
        <Info size={20} color="var(--amber)" style={{ flexShrink: 0, marginTop: 2 }} />
        <div>
          <strong>Two-Point Snapshot Comparison — Not a Continuous Monthly Trend.</strong>{" "}
          {trends.forecast_availability?.methodology_note} Available dates:{" "}
          <strong>{trends.forecast_availability?.available_snapshots?.join(" vs ")}</strong> (14-day gap;{" "}
          {trends.forecast_availability?.minimum_monthly_periods_required} monthly observations required for SARIMAX).
        </div>
      </div>

      <article className="neu-card">
        <div className="card-head">
          <div>
            <div className="card-title">Compare Multiple Skills (up to 5)</div>
            <div className="card-sub">Click skills below to toggle lines on the snapshot comparison chart</div>
          </div>
        </div>
        <SkillSelector skills={availableSkillNames} selected={selectedSkills} onToggle={handleToggleSkill} maxSelected={5} />
      </article>

      <article className="neu-card">
        <div className="card-head">
          <div>
            <div className="card-title">Multi-Board Skill Share Comparison (%)</div>
            <div className="card-sub">Preferred Jobspiq metric: share_of_tech_jobs_pct (controls for crawler volume expansion)</div>
          </div>
        </div>
        <SkillTrendChart snapshots={snapshots} selectedSkills={selectedSkills} />
      </article>

      <article className="neu-card">
        <div className="card-head">
          <div>
            <div className="card-title">Observed Snapshot Table (Top Movers, min 500 postings)</div>
            <div className="card-sub">Indicative 14-day share-point comparison across overlapping 30-day windows</div>
          </div>
        </div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Skill</th>
                <th>2026-10-18 Share (%)</th>
                <th>2026-11-01 Share (%)</th>
                <th>Share Delta (pp)</th>
                <th>Active Jobs (Nov 1)</th>
              </tr>
            </thead>
            <tbody>
              {emerging.map((row) => (
                <tr key={row.skill}>
                  <td><strong>{row.skill}</strong></td>
                  <td>{row.prev_share_pct}%</td>
                  <td>{row.curr_share_pct}%</td>
                  <td style={{ color: row.pct_pt_change >= 0 ? "var(--mint-deep)" : "var(--coral)", fontWeight: 700 }}>
                    {row.pct_pt_change >= 0 ? "+" : ""}{row.pct_pt_change} pp
                  </td>
                  <td>{row.curr_active_jobs.toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </article>
    </div>
  );
}
