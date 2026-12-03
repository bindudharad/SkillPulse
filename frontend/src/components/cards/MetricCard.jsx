export default function MetricCard({
  title,
  subtitle,
  value,
  hint,
  icon: Icon,
  accentColor = "var(--blue)",
  bars,
}) {
  return (
    <article className="neu-card interactive metric-card">
      <div className="metric-top">
        <div>
          <div className="card-title">{title}</div>
          {subtitle && <div className="card-sub">{subtitle}</div>}
        </div>
        {Icon && (
          <div className="metric-icon" style={{ color: accentColor }}>
            <Icon size={18} />
          </div>
        )}
      </div>
      <div className="metric-value">{value ?? "—"}</div>
      {hint && <div className="metric-hint">{hint}</div>}
      {Array.isArray(bars) && bars.length > 0 && (
        <div className="mini-bars" aria-hidden="true">
          {bars.map((pct, idx) => (
            <span
              key={idx}
              style={{
                height: `${Math.max(14, Math.min(100, pct))}%`,
                background:
                  accentColor === "var(--violet)"
                    ? "linear-gradient(180deg, #b1a4f5, #8d79ed)"
                    : accentColor === "var(--mint)"
                    ? "linear-gradient(180deg, #88dfd0, #62cbb8)"
                    : "linear-gradient(180deg, #7c9aff, #547bf3)",
              }}
            />
          ))}
        </div>
      )}
    </article>
  );
}
