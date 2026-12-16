import { useState, useEffect } from "react";
import { NavLink, useLocation } from "react-router-dom";
import { Menu, X, ArrowDown } from "lucide-react";
import PlumbBobMark from "../common/PlumbBobMark";
import MobileMenu from "./MobileMenu";

const APP_NAV_LINKS = [
  { to: "/explorer", label: "Explorer" },
  { to: "/clustering", label: "Clusters" },
  { to: "/trends", label: "Trends" },
  { to: "/geography", label: "Geography" },
  { to: "/roles", label: "Roles" },
  { to: "/salaries", label: "Salaries" },
  { to: "/models", label: "ML Models" },
];

export default function Navbar() {
  const [open, setOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  const { pathname } = useLocation();
  const isHome = pathname === "/";

  useEffect(() => {
    setOpen(false);
  }, [pathname]);

  useEffect(() => {
    const onScroll = () => setScrolled((window.scrollY || 0) > 18);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => {
    const onKey = (e) => {
      if (e.key === "Escape") setOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  return (
    <>
      <header className={`topbar no-print ${isHome ? `topbar-home ${scrolled ? "scrolled" : ""}` : "topbar-app"}`}>
        <NavLink to="/" className="brand" aria-label="SkillPulse home">
          <PlumbBobMark size={22} lineHeight={10} topBar />
          <span>SKILLPULSE</span>
        </NavLink>

        {isHome ? (
          <nav className="top-actions" aria-label="Home navigation">
            <a href="#how-it-works" className="nav-link">
              How it works
            </a>
            <NavLink to="/models" className="nav-link">
              ML Models
            </NavLink>
            <a href="#ml-engine" className="nav-pill-cta">
              Try it <ArrowDown size={13} strokeWidth={2.5} />
            </a>
          </nav>
        ) : (
          <>
            <nav className="nav-links app-nav-center" aria-label="Workspace navigation">
              {APP_NAV_LINKS.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  className={({ isActive }) => `app-nav-link ${isActive ? "active" : ""}`}
                >
                  {item.label}
                </NavLink>
              ))}
            </nav>

            <div className="top-actions">
              <div className="app-nav-meta">
                <span className="app-nav-meta-top">
                  WORKSPACE <strong>SKILLPULSE</strong>
                </span>
                <span className="app-nav-meta-role">INDIA TECH ML</span>
              </div>

              <NavLink to="/" className="app-pill-outline">
                Home
              </NavLink>

              <button
                type="button"
                className="menu-trigger-btn app-mobile-menu-btn"
                aria-label={open ? "Close navigation menu" : "Open navigation menu"}
                aria-expanded={open}
                onClick={() => setOpen((v) => !v)}
              >
                {open ? <X size={15} /> : <Menu size={15} />}
                <span>Menu</span>
              </button>
            </div>
          </>
        )}
      </header>

      <MobileMenu open={open} onClose={() => setOpen(false)} />
    </>
  );
}
