import { useState } from "react";
import { Compass, Sparkles } from "lucide-react";
import { predictRole } from "../../api/client";

const SKILL_PRESETS = [
  "Python", "SQL", "PyTorch", "TensorFlow", "Machine Learning", "React", "TypeScript",
  "Node.js", "Java", "Spring Boot", "AWS", "Docker", "Kubernetes", "Selenium",
  "Power BI", "Tableau", "Spark", "Snowflake", "Cybersecurity", "Android",
];

export default function RoleRecommenderWidget() {
  const [selectedSkills, setSelectedSkills] = useState(["Python", "SQL", "Spark", "AWS"]);
  const [customSkill, setCustomSkill] = useState("");
  const [minExp, setMinExp] = useState("2");
  const [maxExp, setMaxExp] = useState("5");
  const [workMode, setWorkMode] = useState("Hybrid");

  const [result, setResult] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const toggleSkill = (sk) => {
    setSelectedSkills((prev) => (prev.includes(sk) ? prev.filter((s) => s !== sk) : [...prev, sk]));
  };

  const addCustom = () => {
    const clean = customSkill.trim();
    if (!clean) return;
    if (!selectedSkills.includes(clean)) setSelectedSkills((prev) => [...prev, clean]);
    setCustomSkill("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (selectedSkills.length === 0) {
      setError("Select at least one technical skill.");
      return;
    }
    const minVal = Number(minExp);
    const maxVal = Number(maxExp);
    if (Number.isNaN(minVal) || Number.isNaN(maxVal) || minVal < 0 || maxVal < minVal || maxVal > 45) {
      setError("Experience must satisfy 0 ≤ min ≤ max ≤ 45.");
      return;
    }
    setSubmitting(true);
    try {
      const res = await predictRole({
        skills: selectedSkills,
        min_experience_yrs: minVal,
        max_experience_yrs: maxVal,
        work_mode: workMode,
      });
      setResult(res);
    } catch (err) {
      setError(err?.response?.data?.error || err.message || "Role recommendation failed.");
      setResult(null);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <article className="neu-card crosshairs">
      <div className="card-head">
        <div>
          <div className="section-kicker">Live Supervised ML Classifier · POST /api/ml/predict-role</div>
          <div className="card-title">Skill-to-Role Recommender (Top-3 Matches)</div>
          <div className="card-sub">
            Trained strictly on ESCO skills, 13 domain shares, experience & work mode (job titles excluded to prevent leakage)
          </div>
        </div>
        <div className="metric-icon">
          <Compass size={18} />
        </div>
      </div>

      <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 14 }}>
        <div className="pill-list">
          {SKILL_PRESETS.map((sk) => (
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

        <div className="filter-bar" style={{ padding: 14 }}>
          <div className="filter-field" style={{ minWidth: 210 }}>
            <label htmlFor="ml-role-custom">Add Skill</label>
            <div style={{ display: "flex", gap: 6 }}>
              <input
                id="ml-role-custom"
                type="text"
                className="neu-input"
                placeholder="e.g. FastAPI, Kafka"
                value={customSkill}
                onChange={(e) => setCustomSkill(e.target.value)}
                onKeyDown={(e) => { if (e.key === "Enter") { e.preventDefault(); addCustom(); } }}
              />
              <button type="button" className="secondary-btn" onClick={addCustom} style={{ padding: "8px 12px" }}>+</button>
            </div>
          </div>
          <div className="filter-field" style={{ minWidth: 100 }}>
            <label htmlFor="ml-role-min">Min Exp</label>
            <input id="ml-role-min" type="number" min="0" max="40" step="0.5" className="neu-input" value={minExp} onChange={(e) => setMinExp(e.target.value)} />
          </div>
          <div className="filter-field" style={{ minWidth: 100 }}>
            <label htmlFor="ml-role-max">Max Exp</label>
            <input id="ml-role-max" type="number" min="0" max="45" step="0.5" className="neu-input" value={maxExp} onChange={(e) => setMaxExp(e.target.value)} />
          </div>
          <div className="filter-field" style={{ minWidth: 120 }}>
            <label htmlFor="ml-role-mode">Work Mode</label>
            <select id="ml-role-mode" className="neu-select" value={workMode} onChange={(e) => setWorkMode(e.target.value)}>
              <option value="Onsite">Onsite</option>
              <option value="Hybrid">Hybrid</option>
              <option value="Remote">Remote</option>
            </select>
          </div>
          <button type="submit" className="btn-wipe" disabled={submitting}>
            <Sparkles size={14} /> {submitting ? "Classifying..." : "Recommend Roles"}
          </button>
        </div>
      </form>

      {error && (
        <div className="state-panel error" style={{ marginTop: 14, padding: 14 }} role="alert">
          {error}
        </div>
      )}

      {result && (
        <div className="three-grid" style={{ marginTop: 18 }}>
          {(result.top_roles || []).map((item) => {
            const score = item.calibrated_probability ?? item.model_score;
            return (
              <div
                key={item.role_category}
                style={{
                  padding: 16,
                  borderRadius: 12,
                  background: "var(--color-carbon)",
                  border: item.rank === 1 ? "1px solid var(--color-iris)" : "1px solid var(--color-line)",
                }}
              >
                <div className="font-label text-iris">RANK #{item.rank} MATCH</div>
                <div style={{ fontFamily: "var(--font-display)", fontSize: 18, fontWeight: 800, margin: "6px 0" }}>
                  {item.role_category}
                </div>
                {score != null && (
                  <div className="font-mono text-ok" style={{ fontSize: 13 }}>
                    {result.probabilities_calibrated ? "Calibrated Prob: " : "Model Score: "}
                    {(score * 100).toFixed(1)}%
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </article>
  );
}
