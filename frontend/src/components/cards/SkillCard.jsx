export default function SkillCard({ skill, domain, jobCount, demandPct, medianSalary, onClick }) {
  return (
    <button
      type="button"
      className="neu-card interactive"
      style={{ textAlign: "left", border: 0, cursor: onClick ? "pointer" : "default", width: "100%" }}
      onClick={onClick}
    >
      <div className="section-kicker">{domain || "Technical Skill"}</div>
      <div className="card-title" style={{ fontSize: 16, marginBottom: 6 }}>{skill}</div>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 12.5, color: "var(--muted)" }}>
        <span>{jobCount?.toLocaleString()} postings</span>
        <strong style={{ color: "var(--blue)" }}>{demandPct}%</strong>
      </div>
      {medianSalary != null && (
        <div style={{ marginTop: 8, fontSize: 12, color: "var(--mint-deep)", fontWeight: 700 }}>
          Median disclosed: ₹{medianSalary} LPA
        </div>
      )}
    </button>
  );
}
