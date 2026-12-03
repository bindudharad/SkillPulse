import { useState } from "react";
import EmptyState from "../common/EmptyState";

// Equirectangular projection bounded cleanly to India's WGS84 extent (lat 6..37, lng 68..98)
const MIN_LAT = 6.5;
const MAX_LAT = 36.5;
const MIN_LNG = 68.0;
const MAX_LNG = 97.5;

function project(lat, lng, width, height) {
  const x = ((lng - MIN_LNG) / (MAX_LNG - MIN_LNG)) * (width - 60) + 30;
  const y = ((MAX_LAT - lat) / (MAX_LAT - MIN_LAT)) * (height - 50) + 25;
  return { x, y };
}

export default function IndiaCityMap({ cities, selectedCity, onSelectCity }) {
  const [hovered, setHovered] = useState(null);
  const validCities = (cities || []).filter((c) => c.latitude != null && c.longitude != null);

  if (validCities.length === 0) {
    return <EmptyState message="No geocoded Indian city coordinates available." />;
  }

  const maxJobs = Math.max(...validCities.map((c) => c.job_count || 1), 1);
  const active = hovered || validCities.find((c) => c.normalized_city === selectedCity) || validCities[0];
  const W = 520;
  const H = 380;

  return (
    <div className="india-map-wrap">
      <svg viewBox={`0 0 ${W} ${H}`} width="100%" height="360" role="img" aria-label="Interactive India technology hiring coordinate map">
        {/* Subtle coordinate graticule */}
        {[10, 15, 20, 25, 30].map((lat) => {
          const p = project(lat, MIN_LNG, W, H);
          return <line key={lat} x1={20} x2={W - 20} y1={p.y} y2={p.y} stroke="#d5dce7" strokeDasharray="3 5" />;
        })}
        {[72, 77, 82, 87, 92].map((lng) => {
          const p = project(MIN_LAT, lng, W, H);
          return <line key={lng} x1={p.x} x2={p.x} y1={16} y2={H - 16} stroke="#d5dce7" strokeDasharray="3 5" />;
        })}

        {/* Verified city coordinate proportional markers */}
        {validCities.map((c) => {
          const { x, y } = project(c.latitude, c.longitude, W, H);
          const r = 6 + Math.sqrt((c.job_count || 1) / maxJobs) * 20;
          const isSelected = c.normalized_city === selectedCity;
          return (
            <g
              key={`${c.normalized_city}-${c.state}`}
              style={{ cursor: "pointer" }}
              onMouseEnter={() => setHovered(c)}
              onMouseLeave={() => setHovered(null)}
              onClick={() => onSelectCity && onSelectCity(c.normalized_city)}
            >
              <circle
                cx={x}
                cy={y}
                r={r + 4}
                fill={isSelected ? "rgba(84,123,243,0.22)" : "rgba(98,203,184,0.16)"}
              />
              <circle
                cx={x}
                cy={y}
                r={r}
                fill={isSelected ? "#547bf3" : "#7c9aff"}
                stroke="#ffffff"
                strokeWidth={2}
              />
              {["bangalore", "hyderabad", "mumbai", "new delhi", "chennai", "kolkata"].includes(c.normalized_city) && (
                <text
                  x={c.normalized_city === "bangalore" || c.normalized_city === "mumbai" ? x - r - 6 : x + r + 6}
                  y={c.normalized_city === "hyderabad" ? y - r - 4 : y + 4}
                  textAnchor={c.normalized_city === "bangalore" || c.normalized_city === "mumbai" ? "end" : "start"}
                  fontSize="11"
                  fontWeight="700"
                  fill="#202b3b"
                >
                  {c.city}
                </text>
              )}
            </g>
          );
        })}
      </svg>

      {active && (
        <div className="india-map-tooltip">
          <div className="section-kicker" style={{ marginBottom: 4 }}>Verified Coordinate</div>
          <strong>{active.city}, {active.state}</strong>
          <div style={{ marginTop: 4, color: "var(--muted)" }}>
            Postings: <strong style={{ color: "var(--blue)" }}>{active.job_count.toLocaleString()}</strong> ({active.share_of_matched_pct}%)
          </div>
          <div style={{ color: "var(--muted)" }}>
            Lat/Lng: {active.latitude}, {active.longitude}
          </div>
          {active.median_salary_lpa != null && (
            <div style={{ color: "var(--mint-deep)", fontWeight: 700, marginTop: 3 }}>
              Median disclosed: ₹{active.median_salary_lpa} LPA
            </div>
          )}
        </div>
      )}
    </div>
  );
}
