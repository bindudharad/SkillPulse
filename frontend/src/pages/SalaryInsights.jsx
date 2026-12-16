import { useEffect, useState, useCallback } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { fetchSalaries } from "../api/client";
import PageHeader from "../components/layout/PageHeader";
import Loading from "../components/common/Loading";
import ErrorState from "../components/common/ErrorState";
import SalaryEstimatorWidget from "../components/ml/SalaryEstimatorWidget";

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

  const { disclosure_caveat, by_role, by_city, by_experience } = data;

  return (
    <div className="page-stack">
      <PageHeader
        kicker="Compensation Intelligence"
        title="Understand Technology Compensation"
        description={`Disclosed salaries only (> 0 LPA): ${disclosure_caveat.disclosed_salary_jobs.toLocaleString()} of ${disclosure_caveat.total_tech_jobs.toLocaleString()} tech postings (${disclosure_caveat.disclosure_rate_pct}% disclosure rate).`}
        badge="Missing salaries excluded (never zero)"
      />

      <SalaryEstimatorWidget roles={by_role} cities={by_city} />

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
    </div>
  );
}
