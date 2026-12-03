export default function SceneFallback({ onSelectSkill }) {
  const coreSkills = ["Python", "SQL", "Java", "AWS", "React", "Docker", "Kubernetes", "Power BI"];
  return (
    <div className="neu-card" style={{ textAlign: "center" }}>
      <div className="section-kicker">Skill Universe (Lightweight View)</div>
      <div className="pill-list" style={{ justifyContent: "center", marginTop: 12 }}>
        {coreSkills.map((sk) => (
          <button key={sk} type="button" className="pill-btn" onClick={() => onSelectSkill(sk)}>
            {sk}
          </button>
        ))}
      </div>
    </div>
  );
}
