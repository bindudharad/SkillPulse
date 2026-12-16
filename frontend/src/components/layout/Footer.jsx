import { Link } from "react-router-dom";

export default function Footer() {
  return (
    <footer className="footer">
      <div style={{ display: "flex", alignItems: "center", gap: 16, flexWrap: "wrap" }}>
        <span className="font-label" style={{ color: "var(--color-bone)" }}>
          EVIDENCE OVER GUESSWORK.
        </span>
        <span>·</span>
        <Link to="/sources" style={{ color: "var(--color-iris)" }}>
          Data & Proof
        </Link>
        <Link to="/clustering" style={{ color: "var(--color-ash)" }}>
          K-Means ML
        </Link>
      </div>
      <span className="font-mono" style={{ fontSize: 11.5 }}>
        © 2026 <strong>SkillPulse</strong> · ESCO v1.1.1 · Jobspiq (CC BY 4.0) · PII-Redacted India Tech Data
      </span>
    </footer>
  );
}
