import { NavLink } from "react-router-dom";
import { X, ArrowUpRight } from "lucide-react";
import PlumbBobMark from "../common/PlumbBobMark";
import { NAV_ITEMS } from "./navItems";

export default function MobileMenu({ open, onClose }) {
  return (
    <div
      className={`menu-overlay contours ${open ? "open" : ""}`}
      role="dialog"
      aria-modal="true"
      aria-label="Full navigation menu"
    >
      <div className="menu-overlay-top">
        <div className="brand">
          <span className="brand-mark">
            <PlumbBobMark size={20} lineHeight={4} />
          </span>
          <span>
            SKILLPULSE<span className="text-iris">.</span>
          </span>
        </div>
        <button type="button" className="menu-trigger-btn" onClick={onClose}>
          <X size={15} />
          <span>Close</span>
        </button>
      </div>

      <div className="menu-overlay-grid">
        <nav aria-label="All SkillPulse pages">
          <div className="section-kicker" style={{ marginBottom: 14 }}>
            Workspaces & Proof
          </div>
          {NAV_ITEMS.map((item, idx) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              className={({ isActive }) => `menu-big-link ${isActive ? "active" : ""}`}
              onClick={onClose}
            >
              <span>
                <span className="font-mono" style={{ fontSize: 13, color: "var(--color-ash)", marginRight: 14 }}>
                  0{idx + 1}
                </span>
                {item.label}
              </span>
              <ArrowUpRight size={20} />
            </NavLink>
          ))}
        </nav>

        <div className="neu-card crosshairs" style={{ alignSelf: "start" }}>
          <div className="section-kicker">Verified Telemetry</div>
          <h3 className="font-display" style={{ fontSize: "1.4rem", marginBottom: 10 }}>
            INDIA TECH MARKET INTELLIGENCE
          </h3>
          <p style={{ color: "var(--color-ash)", fontSize: 14, lineHeight: 1.6, margin: "0 0 18px" }}>
            32,438 cleaned Indian technology job records, 18,468 project-normalized skill records (mapped against ESCO v1.1.1 where applicable),
            304 verified Indian hiring cities, and trained LightGBM + K-Means pipelines served live via Flask.
          </p>
          <div style={{ display: "flex", alignItems: "center", gap: 10, fontFamily: "var(--font-mono)", fontSize: 12 }}>
            <span className="status-beacon" />
            <span className="text-ok">FLASK API · 17 VERIFIED ENDPOINTS</span>
          </div>
        </div>
      </div>
    </div>
  );
}
