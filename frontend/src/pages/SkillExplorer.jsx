import { useEffect, useState, useCallback } from "react";
import { useSearchParams } from "react-router-dom";
import { Search, Cpu, IndianRupee, MapPin, Briefcase } from "lucide-react";
import { fetchSkillProfile } from "../api/client";
import PageHeader from "../components/layout/PageHeader";
import MetricCard from "../components/cards/MetricCard";
import Loading from "../components/common/Loading";
import ErrorState from "../components/common/ErrorState";

const SHORTCUTS = ["Python", "SQL", "Java", "AWS", "React", "Machine Learning", "Docker", "Kubernetes", "Power BI"];

export default function SkillExplorer() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialSkill = searchParams.get("skill") || "Python";
  const [query, setQuery] = useState(initialSkill);
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const searchSkill = useCallback((term) => {
    setLoading(true);
    setError("");
    fetchSkillProfile(term)
      .then(setProfile)
      .catch((err) => {
        setProfile(null);
        setError(err?.response?.data?.error || err.message);
      })
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    const paramSkill = searchParams.get("skill") || "Python";
    setQuery(paramSkill);
    searchSkill(paramSkill);
  }, [searchParams, searchSkill]);

  const selectAndSync = (term) => {
    setQuery(term);
    setSearchParams({ skill: term });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (query.trim()) selectAndSync(query.trim());
  };

  return (
    <div className="page-stack">
      <PageHeader
        kicker="Skill Intelligence"
        title="Explore Any Technical Skill"
        description="Search any ESCO-normalized or canonical technical skill to inspect demand share, associated co-skills, top hiring cities, roles, and disclosed salary quartiles."
      />

      <article className="neu-card">
        <form onSubmit={handleSubmit} style={{ display: "flex", gap: 12, flexWrap: "wrap", marginBottom: 16 }}>
          <input
            type="text"
            className="neu-input"
            style={{ flex: 1, minWidth: 240 }}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search technical skill (e.g., Python, SQL, AWS, Java, Kubernetes)..."
            aria-label="Search technical skill"
          />
          <button type="submit" className="primary-btn">
            <Search size={16} /> Explore Skill
          </button>
        </form>
        <div className="pill-list">
          {SHORTCUTS.map((sk) => (
            <button
              key={sk}
              type="button"
              className={`pill-btn ${query.toLowerCase() === sk.toLowerCase() ? "active" : ""}`}
              onClick={() => selectAndSync(sk)}
            >
              {sk}
            </button>
          ))}
        </div>
      </article>

      {loading && <Loading />}
      {error && <ErrorState message={error} onRetry={() => searchSkill(query)} />}

      {!loading && profile && (
        <>
          <section className="kpi-grid">
            <MetricCard title="Canonical Skill" value={profile.skill} subtitle={profile.domain} hint={`Source: ${profile.normalization_source}`} icon={Cpu} />
            <MetricCard title="Job Postings" value={profile.job_count.toLocaleString()} hint={`${profile.demand_pct}% of tech market`} icon={Briefcase} accentColor="var(--violet)" />
            <MetricCard
              title="Median Disclosed LPA"
              value={profile.salary_stats?.median_salary_lpa != null ? `₹${profile.salary_stats.median_salary_lpa}` : "Undisclosed"}
              hint={profile.salary_stats ? `Q1 ₹${profile.salary_stats.p25_salary_lpa} · Q3 ₹${profile.salary_stats.p75_salary_lpa} (n=${profile.salary_stats.disclosed_jobs})` : "No disclosed sample"}
              icon={IndianRupee}
              accentColor="var(--mint)"
            />
            <MetricCard
              title="Role / City Breadth"
              value={`${profile.features?.role_breadth ?? 0} / ${profile.features?.city_breadth ?? 0}`}
              hint={`Fresher share: ${profile.features?.fresher_share_pct ?? 0}%`}
              icon={MapPin}
            />
          </section>

          {profile.associated_skills?.length > 0 && (
            <article className="neu-card">
              <div className="card-head">
                <div>
                  <div className="card-title">Frequently Co-Occurring Skills</div>
                  <div className="card-sub">Click any associated skill to jump directly to its profile</div>
                </div>
              </div>
              <div className="pill-list">
                {profile.associated_skills.map((a) => (
                  <button key={a.skill} type="button" className="pill-btn" onClick={() => selectAndSync(a.skill)}>
                    {a.skill} · {a.cooccurrence_jobs} jobs (J={a.jaccard_similarity})
                  </button>
                ))}
              </div>
            </article>
          )}

          <section className="analytics-grid">
            <article className="neu-card">
              <div className="card-head">
                <div>
                  <div className="card-title">Top Roles Requiring {profile.skill}</div>
                  <div className="card-sub">Role-specific demand share (%)</div>
                </div>
              </div>
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr><th>Role</th><th>Postings</th><th>Role Share %</th></tr>
                  </thead>
                  <tbody>
                    {profile.top_roles.map((r) => (
                      <tr key={r.role_category}>
                        <td>{r.role_category}</td>
                        <td>{r.job_count.toLocaleString()}</td>
                        <td><strong>{r.role_skill_demand_pct}%</strong></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </article>

            <article className="neu-card">
              <div className="card-head">
                <div>
                  <div className="card-title">Top Cities Requiring {profile.skill}</div>
                  <div className="card-sub">City-specific demand share (%)</div>
                </div>
              </div>
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr><th>City</th><th>State</th><th>Postings</th><th>City Share %</th></tr>
                  </thead>
                  <tbody>
                    {profile.top_cities.map((c) => (
                      <tr key={`${c.city}-${c.state}`}>
                        <td>{c.city}</td>
                        <td>{c.state}</td>
                        <td>{c.job_count.toLocaleString()}</td>
                        <td><strong>{c.city_skill_demand_pct}%</strong></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </article>
          </section>
        </>
      )}
    </div>
  );
}
