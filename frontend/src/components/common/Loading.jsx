export default function Loading({ message = "Loading verified SkillPulse analytics..." }) {
  return (
    <div className="page-stack" role="status" aria-live="polite" aria-label={message}>
      <div className="kpi-grid">
        <div className="skeleton-card" />
        <div className="skeleton-card" />
        <div className="skeleton-card" />
        <div className="skeleton-card" />
      </div>
      <div className="state-panel">{message}</div>
    </div>
  );
}
