export default function RoleSelector({ roles, selectedRole, onSelect }) {
  return (
    <div className="pill-list" role="group" aria-label="Select technology job role">
      {roles.map((r) => (
        <button
          key={r.role_category}
          type="button"
          className={`pill-btn ${selectedRole === r.role_category ? "active" : ""}`}
          onClick={() => onSelect(r.role_category)}
          aria-pressed={selectedRole === r.role_category}
        >
          {r.role_category} ({r.job_count.toLocaleString()})
        </button>
      ))}
    </div>
  );
}
