import { NavLink } from "react-router-dom";
import { NAV_ITEMS } from "./Navbar";

export default function MobileMenu({ open, onClose }) {
  return (
    <nav className={`mobile-drawer ${open ? "open" : ""}`} aria-label="Mobile navigation">
      {NAV_ITEMS.map((item) => (
        <NavLink
          key={item.to}
          to={item.to}
          end={item.to === "/"}
          className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
          onClick={onClose}
        >
          {item.label}
        </NavLink>
      ))}
      <NavLink
        to="/sources"
        className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
        onClick={onClose}
      >
        Data Sources & Methodology
      </NavLink>
    </nav>
  );
}
