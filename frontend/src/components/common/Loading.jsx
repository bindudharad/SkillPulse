import PlumbBobMark from "./PlumbBobMark";

export default function Loading({ message = "Calibrating verified SkillPulse telemetry..." }) {
  return (
    <div className="page-stack" role="status" aria-live="polite" aria-label={message}>
      <div className="state-panel crosshairs">
        <PlumbBobMark size={26} lineHeight={16} swinging />
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <span className="status-beacon" />
          <span className="font-label" style={{ color: "var(--color-bone)" }}>
            {message}
          </span>
        </div>
        <div className="plumb-loader-rail" aria-hidden="true" />
      </div>

      <div className="kpi-grid">
        <div className="skeleton-card" />
        <div className="skeleton-card" />
        <div className="skeleton-card" />
        <div className="skeleton-card" />
      </div>
    </div>
  );
}
