export default function FloatingInsight({ className, label, value, accent }) {
  return (
    <div className={`float-label ${className || ""}`}>
      {label}
      <strong>
        {value}{" "}
        {accent && <span style={{ color: "var(--mint-deep)" }}>{accent}</span>}
      </strong>
    </div>
  );
}
