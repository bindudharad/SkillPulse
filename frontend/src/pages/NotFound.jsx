import { Link } from "react-router-dom";
import { ArrowLeft, Compass } from "lucide-react";

export default function NotFound() {
  return (
    <div className="page-stack" style={{ alignItems: "center", paddingTop: 40 }}>
      <article className="neu-card" style={{ maxWidth: 520, textAlign: "center", padding: 36 }}>
        <div className="metric-icon" style={{ margin: "0 auto 16px" }}>
          <Compass size={22} />
        </div>
        <div className="section-kicker">404 · Page Not Found</div>
        <h1 style={{ fontSize: 30, marginBottom: 10 }}>We couldn&apos;t find that view.</h1>
        <p style={{ color: "var(--muted)", margin: "0 0 24px", fontSize: 14.5 }}>
          The route you requested does not exist in SkillPulse. Return to the market overview to continue exploring.
        </p>
        <Link to="/" className="primary-btn">
          <ArrowLeft size={16} /> Back to Overview
        </Link>
      </article>
    </div>
  );
}
