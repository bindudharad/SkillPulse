import { useEffect, useState, useCallback } from "react";
import { IndianRupee, Briefcase, MapPin, ShieldAlert } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { fetchSalaries } from "../api/client";
import PageHeader from "../components/layout/PageHeader";
import MetricCard from "../components/cards/MetricCard";
import Loading from "../components/common/Loading";
import ErrorState from "../components/common/ErrorState";

export default function SalaryInsights() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(() => {
    setLoading(true);
    setError("");
    fetchSalaries({ limit: 15, min_disclosed: 25 })
      .then(setData)
      .catch((err) => setError(err?.response?.data?.error || err.message))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  if (loading) return <Loading />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!data) return null;

  const { disclosure_caveat, top_paying_skills, by_role, by_city, by_experience, jobspiq_benchmark_2026_11_01 } = data;

  return (
    <div className="page-stack">
      <PageHeader
        kicker="Compensation Intelligence"
        title="Understand Technology Compensation"
        description={`Disclosed salaries only (> 0 LPA): ${disclosure_caveat.disclosed_salary_jobs.toLocaleString()} of ${disclosure_caveat.total_tech_jobs.toLocaleString()} tech postings (${disclosure_caveat.disclosure_rate_pct}% disclosure rate).`}
        badge="Missing salaries excluded (never zero)"
      />

      <div className="notice-card warn-accent">
        <ShieldAlert size={20} color="var(--amber)" style={{ flexShrink: 0, marginTop: 2 }} />
        <div>
          <strong>Disclosure & Selection Bias Caveat:</strong> {disclosure_caveat.note}
        </div>
      </div>

      <section className="kpi-grid">
        <MetricCard title="Disclosed Postings" value={disclosure_caveat.disclosed_salary_jobs.toLocaleString()} hint={`${disclosure_caveat.disclosure_rate_pct}% of primary tech postings`} icon={IndianRupee} />
        <MetricCard title="Roles Benchmarked" value={by_role.length} hint="Disclosed medians (LPA)" icon={Briefcase} accentColor="var(--violet)" />
        <MetricCard title="Cities Benchmarked" value={by_city.length} hint="Min 20 disclosed postings" icon={MapPin} accentColor="var(--mint)" />
        <MetricCard title="Jobspiq Stated Groups" value={jobspiq_benchmark_2026_11_01.items.length} hint="Independent CC BY 4.0 benchmark" icon={IndianRupee} />
      </section>

      <section className="analytics-grid">
        <article className="neu-card">
          <div className="card-head">
            <div>
              <div className="card-title">Median Disclosed Salary by Experience Band (LPA)</div>
              <div className="card-sub">Posting-level Naukri tech observations</div>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={by_experience} margin={{ left: 6, right: 18, bottom: 32 }}>
              <CartesianGrid strokeDasharray="4 6" stroke="#d5dce7" />
              <XAxis dataKey="experience_band" angle={-16} textAnchor="end" interval={0} tick={{ fontSize: 11, fill: "#202b3b" }} />
              <YAxis unit=" LPA" tick={{ fontSize: 12, fill: "#778397" }} />
              <Tooltip contentStyle={{ background: "#f4f7fc", border: "1px solid #d5dce7", borderRadius: 12 }} />
              <Bar dataKey="median_salary_lpa" name="Median LPA" fill="#547bf3" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </article>

        <article className="neu-card">
          <div className="card-head">
            <div>
              <div className="card-title">Median Disclosed Salary by City (LPA)</div>
              <div className="card-sub">Top Indian cities with ≥ 20 disclosed tech salaries</div>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={by_city.slice(0, 10)} margin={{ left: 6, right: 18, bottom: 32 }}>
              <CartesianGrid strokeDasharray="4 6" stroke="#d5dce7" />
              <XAxis dataKey="city" angle={-22} textAnchor="end" interval={0} tick={{ fontSize: 11, fill: "#202b3b" }} />
              <YAxis unit=" LPA" tick={{ fontSize: 12, fill: "#778397" }} />
              <Tooltip contentStyle={{ background: "#f4f7fc", border: "1px solid #d5dce7", borderRadius: 12 }} />
              <Bar dataKey="median_salary_lpa" name="Median LPA" fill="#62cbb8" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </article>
      </section>

      <section className="analytics-grid">
        <article className="neu-card">
          <div className="card-head">
            <div>
              <div className="card-title">Posting-Level Skill Salary Quartiles (n ≥ 25)</div>
              <div className="card-sub">Naukri tech postings (disclosed salaries only)</div>
            </div>
          </div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr><th>Skill</th><th>n</th><th>Q1 LPA</th><th>Median LPA</th><th>Q3 LPA</th></tr>
              </thead>
              <tbody>
                {top_paying_skills.map((s) => (
                  <tr key={s.canonical_skill_id}>
                    <td><strong>{s.skill}</strong></td>
                    <td>{s.disclosed_jobs}</td>
                    <td>₹{s.p25_salary_lpa}</td>
                    <td style={{ color: "var(--blue)", fontWeight: 700 }}>₹{s.median_salary_lpa}</td>
                    <td>₹{s.p75_salary_lpa}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </article>

        <article className="neu-card">
          <div className="card-head">
            <div>
              <div className="card-title">Independent Benchmark: Jobspiq Employer-Stated Quartiles</div>
              <div className="card-sub">{jobspiq_benchmark_2026_11_01.attribution} (90-day window, aggregate statistics only)</div>
            </div>
          </div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr><th>Group</th><th>Type</th><th>n</th><th>Q1</th><th>Median</th><th>Q3</th></tr>
              </thead>
              <tbody>
                {jobspiq_benchmark_2026_11_01.items.slice(0, 15).map((b) => (
                  <tr key={`${b.group_type}-${b.group}`}>
                    <td><strong>{b.group}</strong></td>
                    <td>{b.group_type}</td>
                    <td>{b.stated_salaries}</td>
                    <td>₹{b.lower_quartile_lpa}</td>
                    <td style={{ color: "var(--mint-deep)", fontWeight: 700 }}>₹{b.median_lpa}</td>
                    <td>₹{b.upper_quartile_lpa}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </article>
      </section>
    </div>
  );
}
