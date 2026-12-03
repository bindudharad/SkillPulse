export default function SkillSelector({ skills, selected, onToggle, maxSelected = 5 }) {
  return (
    <div className="pill-list" role="group" aria-label="Select skills to compare">
      {skills.map((sk) => {
        const isActive = selected.includes(sk);
        return (
          <button
            key={sk}
            type="button"
            className={`pill-btn ${isActive ? "active" : ""}`}
            onClick={() => onToggle(sk, maxSelected)}
            aria-pressed={isActive}
          >
            {sk}
          </button>
        );
      })}
    </div>
  );
}
