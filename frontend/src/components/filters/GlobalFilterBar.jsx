import { RotateCcw } from "lucide-react";
import { useFilters } from "../../context/FilterContext";

export default function GlobalFilterBar({ showCity = true, showState = true, showRole = true, showWorkMode = false }) {
  const { filters, options, updateFilter, resetFilters } = useFilters();
  const hasActive = Object.values(filters).some(Boolean);

  return (
    <div className="filter-bar no-print">
      {showCity && (
        <div className="filter-field">
          <label htmlFor="filter-city">City</label>
          <select
            id="filter-city"
            className="neu-select"
            value={filters.city}
            onChange={(e) => updateFilter("city", e.target.value)}
          >
            <option value="">All India Cities</option>
            {options.cities.map((c) => (
              <option key={c.value} value={c.value}>{c.label}</option>
            ))}
          </select>
        </div>
      )}

      {showState && (
        <div className="filter-field">
          <label htmlFor="filter-state">State</label>
          <select
            id="filter-state"
            className="neu-select"
            value={filters.state}
            onChange={(e) => updateFilter("state", e.target.value)}
          >
            <option value="">All States / UTs</option>
            {options.states.map((st) => (
              <option key={st} value={st}>{st}</option>
            ))}
          </select>
        </div>
      )}

      {showRole && (
        <div className="filter-field">
          <label htmlFor="filter-role">Job Role</label>
          <select
            id="filter-role"
            className="neu-select"
            value={filters.role}
            onChange={(e) => updateFilter("role", e.target.value)}
          >
            <option value="">All Tech Roles</option>
            {options.roles.map((r) => (
              <option key={r} value={r}>{r}</option>
            ))}
          </select>
        </div>
      )}

      {showWorkMode && (
        <div className="filter-field">
          <label htmlFor="filter-mode">Work Mode</label>
          <select
            id="filter-mode"
            className="neu-select"
            value={filters.work_mode}
            onChange={(e) => updateFilter("work_mode", e.target.value)}
          >
            <option value="">All Modes</option>
            {options.work_modes.map((m) => (
              <option key={m} value={m}>{m}</option>
            ))}
          </select>
        </div>
      )}

      {hasActive && (
        <button type="button" className="secondary-btn" onClick={resetFilters} style={{ marginTop: 16 }}>
          <RotateCcw size={14} /> Reset Filters
        </button>
      )}
    </div>
  );
}
