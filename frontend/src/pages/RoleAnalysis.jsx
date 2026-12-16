import { useEffect, useState, useCallback } from "react";
import { Briefcase, IndianRupee, GraduationCap, Clock } from "lucide-react";
import { fetchRoles, fetchRoleSkills } from "../api/client";
import PageHeader from "../components/layout/PageHeader";
import RoleSelector from "../components/filters/RoleSelector";
import MetricCard from "../components/cards/MetricCard";
import RoleSkillChart from "../components/charts/RoleSkillChart";
import Loading from "../components/common/Loading";
import ErrorState from "../components/common/ErrorState";
import RoleRecommenderWidget from "../components/ml/RoleRecommenderWidget";

export default function RoleAnalysis() {
  const [roles, setRoles] = useState([]);
  const [totalJobs, setTotalJobs] = useState(0);
  const [selectedRole, setSelectedRole] = useState("Software Engineer");
  const [roleSkills, setRoleSkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(() => {
    setLoading(true);
    setError("");
    fetchRoles()
      .then((res) => {
        const list = res.items || [];
        setRoles(list);
        setTotalJobs(res.total_jobs || 0);
        if (list.length) setSelectedRole(list[0].role_category);
      })
      .catch((err) => setError(err?.response?.data?.error || err.message))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  useEffect(() => {
    if (!selectedRole) return;
    fetchRoleSkills({ role: selectedRole, limit: 12 })
      .then((res) => setRoleSkills(res.items || []))
      .catch(() => setRoleSkills([]));
  }, [selectedRole]);

  if (loading) return <Loading />;
  if (error) return <ErrorState message={error} onRetry={load} />;

  const activeRole = roles.find((r) => r.role_category === selectedRole);

  return (
    <div className="page-stack">
      <PageHeader
        kicker="Career Intelligence"
        title="Skills Behind Every Career"
        description={`Explore required skills, experience levels, and disclosed compensation across ${roles.length} standardized technology role families (${totalJobs.toLocaleString()} postings).`}
        badge="Denominator: Role-specific postings"
      />

      <RoleRecommenderWidget />

      <article className="neu-card">
        <div className="card-head">
          <div>
            <div className="card-title">Select a Technology Role</div>
            <div className="card-sub">Switch roles to inspect role-specific skill demand percentages</div>
          </div>
        </div>
        <RoleSelector roles={roles} selectedRole={selectedRole} onSelect={setSelectedRole} />
      </article>

      {activeRole && (
        <section className="kpi-grid">
          <MetricCard title="Role Postings" value={activeRole.job_count.toLocaleString()} hint={`${activeRole.share_pct}% of tech market`} icon={Briefcase} />
          <MetricCard title="Median Disclosed LPA" value={activeRole.median_salary_lpa != null ? `₹${activeRole.median_salary_lpa}` : "Undisclosed"} hint={`n = ${activeRole.disclosed_salary_count} disclosed`} icon={IndianRupee} accentColor="var(--mint)" />
          <MetricCard title="Avg Min Experience" value={activeRole.avg_min_experience != null ? `${activeRole.avg_min_experience} yrs` : "—"} hint="Mean minimum requirement" icon={Clock} accentColor="var(--violet)" />
          <MetricCard title="Fresher Accessible" value={`${activeRole.fresher_share_pct}%`} hint="Min experience ≤ 2 yrs" icon={GraduationCap} />
        </section>
      )}

      <section className="analytics-grid">
        <article className="neu-card">
          <div className="card-head">
            <div>
              <div className="card-title">Top Required Skills: {selectedRole}</div>
              <div className="card-sub">Percentage of {selectedRole} postings mentioning each canonical skill</div>
            </div>
          </div>
          <RoleSkillChart data={roleSkills} />
        </article>

        <article className="neu-card">
          <div className="card-head">
            <div>
              <div className="card-title">Role Comparison Table</div>
              <div className="card-sub">Volume, disclosed median LPA, experience & fresher accessibility</div>
            </div>
          </div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr><th>Role Category</th><th>Postings</th><th>Median LPA</th><th>Avg Exp</th><th>Fresher %</th></tr>
              </thead>
              <tbody>
                {roles.map((r) => (
                  <tr key={r.role_category} style={{ cursor: "pointer" }} onClick={() => setSelectedRole(r.role_category)}>
                    <td><strong>{r.role_category}</strong></td>
                    <td>{r.job_count.toLocaleString()}</td>
                    <td>{r.median_salary_lpa != null ? `₹${r.median_salary_lpa}` : "—"}</td>
                    <td>{r.avg_min_experience != null ? `${r.avg_min_experience} yrs` : "—"}</td>
                    <td>{r.fresher_share_pct}%</td>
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
