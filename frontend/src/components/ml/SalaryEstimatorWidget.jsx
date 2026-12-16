import { useState } from "react";
import { Sparkles, IndianRupee, ShieldAlert } from "lucide-react";
import { predictSalary } from "../../api/client";

const QUICK_SKILLS = [
  "Python", "SQL", "Java", "JavaScript", "React", "AWS", "Docker",
  "Kubernetes", "Machine Learning", "Node.js", "TypeScript", "PyTorch",
  "Snowflake", "Spark", "Spring Boot", "Azure", "DevOps", "Power BI",
];

const DEFAULT_ROLES = [
  "Software Engineer", "Full Stack Developer", "Data Engineer", "Data Scientist",
  "ML / AI Engineer", "DevOps / Cloud Engineer", "Backend Developer",
  "Frontend Developer", "QA / Test Engineer", "Technical Lead / Architect",
  "Data Analyst", "Business Analyst", "Security Engineer", "Mobile Developer",
];

const DEFAULT_CITIES = [
  "bangalore", "hyderabad", "pune", "chennai", "noida", "gurgaon",
  "mumbai", "ahmedabad", "kolkata", "new delhi", "other",
];

export default function SalaryEstimatorWidget({ roles = [], cities = [] }) {
  const [selectedSkills, setSelectedSkills] = useState(["Python", "SQL", "AWS"]);
  const [customSkill, setCustomSkill] = useState("");
  const [roleCategory, setRoleCategory] = useState("Data Engineer");
  const [city, setCity] = useState("bangalore");
  const [minExp, setMinExp] = useState("3");
  const [maxExp, setMaxExp] = useState("6");
  const [workMode, setWorkMode] = useState("Hybrid");

  const [result, setResult] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const roleOptions = roles.length ? roles.map((r) => r.role_category) : DEFAULT_ROLES;
  const cityOptions = cities.length ? [...new Set([...cities.map((c) => c.city.toLowerCase()), "other"])] : DEFAULT_CITIES;

  const toggleSkill = (sk) => {
    setSelectedSkills((prev) => (prev.includes(sk) ? prev.filter((s) => s !== sk) : [...prev, sk]));
  };

  const addCustomSkill = () => {
    const clean = customSkill.trim();
    if (!clean) return;
    if (!selectedSkills.includes(clean)) setSelectedSkills((prev) => [...prev, clean]);
    setCustomSkill("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    const minVal = Number(minExp);
    const maxVal = Number(maxExp);
    if (selectedSkills.length === 0) {
      setError("Please select or enter at least one technical skill.");
      return;
    }
    if (Number.isNaN(minVal) || Number.isNaN(maxVal) || minVal < 0 || maxVal < minVal || maxVal > 45) {
      setError("Experience range must satisfy 0 ≤ min ≤ max ≤ 45 years.");
      return;
    }

    setSubmitting(true);
    try {
      const res = await predictSalary({
        skills: selectedSkills,
        role_category: roleCategory,
        city,
        min_experience_yrs: minVal,
        max_experience_yrs: maxVal,
        work_mode: workMode,
      });
      setResult(res);
    } catch (err) {
      setError(err?.response?.data?.error || err.message || "Prediction request failed.");
      setResult(null);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <article className="neu-card crosshairs">
      <div className="card-head">
        <div>
          <div className="section-kicker">Live Supervised ML Inference · POST /api/ml/predict-salary</div>
          <div className="card-title">AI Tech Salary Estimator (LPA)</div>
          <div className="card-sub">
            Powered by the trained log1p regression pipeline evaluated on held-out Indian tech job postings
          </div>
        </div>
        <div className="metric-icon">
          <Sparkles size={18} />
        </div>
      </div>

      <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 16 }}>
        <div className="filter-bar" style={{ padding: 14 }}>
          <div className="filter-field">
            <label htmlFor="ml-sal-role">Job Role</label>
            <select id="ml-sal-role" className="neu-select" value={roleCategory} onChange={(e) => setRoleCategory(e.target.value)}>
              {roleOptions.map((r) => (
                <option key={r} value={r}>{r}</option>
              ))}
            </select>
          </div>
          <div className="filter-field">
            <label htmlFor="ml-sal-city">City</label>
            <select id="ml-sal-city" className="neu-select" value={city} onChange={(e) => setCity(e.target.value)}>
              {cityOptions.map((c) => (
                <option key={c} value={c}>{c.charAt(0).toUpperCase() + c.slice(1)}</option>
              ))}
            </select>
          </div>
          <div className="filter-field" style={{ minWidth: 110 }}>
            <label htmlFor="ml-sal-min">Min Exp (yrs)</label>
            <input id="ml-sal-min" type="number" min="0" max="40" step="0.5" className="neu-input" value={minExp} onChange={(e) => setMinExp(e.target.value)} />
          </div>
          <div className="filter-field" style={{ minWidth: 110 }}>
            <label htmlFor="ml-sal-max">Max Exp (yrs)</label>
            <input id="ml-sal-max" type="number" min="0" max="45" step="0.5" className="neu-input" value={maxExp} onChange={(e) => setMaxExp(e.target.value)} />
          </div>
          <div className="filter-field" style={{ minWidth: 130 }}>
            <label htmlFor="ml-sal-mode">Work Mode</label>
            <select id="ml-sal-mode" className="neu-select" value={workMode} onChange={(e) => setWorkMode(e.target.value)}>
              <option value="Onsite">Onsite</option>
              <option value="Hybrid">Hybrid</option>
              <option value="Remote">Remote</option>
            </select>
          </div>
        </div>

        <div>
          <div className="font-label" style={{ color: "var(--color-ash)", marginBottom: 8 }}>
            Technical Skills ({selectedSkills.length} selected)
          </div>
          <div className="pill-list" style={{ marginBottom: 10 }}>
            {QUICK_SKILLS.map((sk) => (
              <button
                key={sk}
                type="button"
                className={`pill-btn ${selectedSkills.includes(sk) ? "active" : ""}`}
                onClick={() => toggleSkill(sk)}
              >
                {sk}
              </button>
            ))}
          </div>
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap", alignItems: "center" }}>
            <input
              type="text"
              className="neu-input"
              placeholder="Add custom skill (e.g. FastAPI, Airflow)"
              value={customSkill}
              onChange={(e) => setCustomSkill(e.target.value)}
              onKeyDown={(e) => { if (e.key === "Enter") { e.preventDefault(); addCustomSkill(); } }}
              style={{ minWidth: 240 }}
            />
            <button type="button" className="secondary-btn" onClick={addCustomSkill}>
              + Add Skill
            </button>
            <button type="submit" className="btn-wipe" disabled={submitting}>
              <IndianRupee size={14} /> {submitting ? "Predicting..." : "Predict Salary (LPA)"}
            </button>
          </div>
        </div>
      </form>

      {error && (
        <div className="state-panel error" style={{ marginTop: 16, padding: 14 }} role="alert">
          {error}
        </div>
      )}

      {result && (
        <div
          style={{
            marginTop: 20,
            padding: 20,
            borderRadius: 12,
            background: "var(--color-carbon)",
            border: "1px solid rgba(163,156,255,0.4)",
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(190px, 1fr))",
            gap: 16,
          }}
        >
          <div>
            <div className="font-label text-iris">Predicted Annual Salary</div>
            <div className="metric-value text-ok" style={{ margin: "6px 0 4px" }}>
              ₹{result.predicted_salary_lpa} LPA
            </div>
            {result.lower_lpa != null && result.upper_lpa != null && (
              <div className="font-mono" style={{ fontSize: 12, color: "var(--color-ash)" }}>
                80% Calibrated Band: ₹{result.lower_lpa} – ₹{result.upper_lpa} LPA
              </div>
            )}
          </div>

          <div>
            <div className="font-label" style={{ color: "var(--color-ash)" }}>Model & Held-Out Test Metrics</div>
            <div className="font-mono" style={{ fontSize: 12.5, marginTop: 6, lineHeight: 1.7 }}>
              <div>Algorithm: <strong>{result.best_algorithm}</strong> (v{result.model_version})</div>
              <div>Test MAE: <strong className="text-iris">₹{result.test_mae_lpa} LPA</strong> · R²: <strong className="text-ok">{result.test_r2}</strong></div>
              <div>Matched ESCO Skills: <strong>{result.matched_skill_count}</strong></div>
            </div>
          </div>

          <div style={{ gridColumn: "1 / -1", borderTop: "1px solid var(--color-line)", paddingTop: 12, display: "flex", gap: 10, alignItems: "flex-start" }}>
            <ShieldAlert size={16} color="var(--color-major)" style={{ flexShrink: 0, marginTop: 2 }} />
            <span style={{ fontSize: 12, color: "var(--color-ash)", lineHeight: 1.5 }}>
              {result.disclosure_caveat}
              {result.unmatched_skills?.length > 0 && ` Unrecognized skills ignored: ${result.unmatched_skills.join(", ")}.`}
            </span>
          </div>
        </div>
      )}
    </article>
  );
}
