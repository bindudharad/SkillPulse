import { useState } from "react";
import { NavLink } from "react-router-dom";
import { Activity, Menu, X, Printer, Database } from "lucide-react";
import MobileMenu from "./MobileMenu";

export const NAV_ITEMS = [
  { to: "/", label: "Overview" },
  { to: "/trends", label: "Skill Trends" },
  { to: "/geography", label: "Geography" },
  { to: "/roles", label: "Roles" },
  { to: "/explorer", label: "Explorer" },
  { to: "/salaries", label: "Salaries" },
  { to: "/clustering", label: "Clusters" },
  { to: "/forecasting", label: "Forecasting" },
];

export default function Navbar() {
  const [open, setOpen] = useState(false);

  return (
    <header className="topbar no-print">
      <NavLink to="/" className="brand" aria-label="SkillPulse home">
        <span className="brand-mark">
          <Activity size={20} strokeWidth={2.4} />
        </span>
        <span>
          SkillPulse<span style={{ color: "var(--blue)" }}>.</span>
        </span>
      </NavLink>

      <nav className="nav-links" aria-label="Primary navigation">
        {NAV_ITEMS.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === "/"}
            className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
          >
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className="top-actions">
        <NavLink to="/sources" className="icon-btn" title="Data Sources & Methodology" aria-label="Data Sources">
          <Database size={17} />
        </NavLink>
        <button
          type="button"
          className="icon-btn"
          title="Generate Print / PDF Report"
          aria-label="Generate PDF Report"
          onClick={() => window.print()}
        >
          <Printer size={17} />
        </button>
        <button
          type="button"
          className="icon-btn mobile-menu-btn"
          aria-label={open ? "Close navigation menu" : "Open navigation menu"}
          aria-expanded={open}
          onClick={() => setOpen((v) => !v)}
        >
          {open ? <X size={18} /> : <Menu size={18} />}
        </button>
      </div>

      <MobileMenu open={open} onClose={() => setOpen(false)} />
    </header>
  );
}
