import { useState } from "react";
import { geoMercator, geoPath } from "d3-geo";
import { feature, mesh } from "topojson-client";
import indiaTopology from "../../data/india-states.topo.json";
import EmptyState from "../common/EmptyState";

const W = 520;
const H = 380;

const statesGeo = feature(indiaTopology, indiaTopology.objects.states);
const stateBordersGeo = mesh(indiaTopology, indiaTopology.objects.states, (a, b) => a !== b);
const indiaOutlineGeo = mesh(indiaTopology, indiaTopology.objects.states, (a, b) => a === b);

const projection = geoMercator().fitExtent(
  [
    [16, 12],
    [W - 105, H - 12],
  ],
  statesGeo
);
const pathGenerator = geoPath(projection);

const statePaths = statesGeo.features.map((f, idx) => ({
  id: f.properties?.st_code || f.properties?.st_nm || idx,
  d: pathGenerator(f),
}));
const internalBordersPath = pathGenerator(stateBordersGeo);
const outerBoundaryPath = pathGenerator(indiaOutlineGeo);

function project(lat, lng) {
  const coords = projection([Number(lng), Number(lat)]);
  if (!coords) return null;
  return { x: coords[0], y: coords[1] };
}

export default function IndiaCityMap({ cities, selectedCity, onSelectCity }) {
  const [hovered, setHovered] = useState(null);
  const validCities = (cities || []).filter((c) => c.latitude != null && c.longitude != null);

  if (validCities.length === 0) {
    return <EmptyState message="No geocoded Indian city coordinates available." />;
  }

  const maxJobs = Math.max(...validCities.map((c) => c.job_count || 1), 1);
  const active = hovered || validCities.find((c) => c.normalized_city === selectedCity) || validCities[0];

  return (
    <div className="india-map-wrap">
      <svg
        viewBox={`0 0 ${W} ${H}`}
        width="100%"
        height="360"
        style={{ display: "block", width: "100%", height: "auto", maxHeight: 360 }}
        role="img"
        aria-label="Interactive India technology hiring coordinate map"
      >
        {[10, 15, 20, 25, 30].map((lat) => {
          const p = project(lat, 82.5);
          return p ? (
            <line
              key={lat}
              x1={16}
              x2={W - 16}
              y1={p.y}
              y2={p.y}
              stroke="#2e2e34"
              strokeOpacity={0.55}
              strokeDasharray="3 5"
            />
          ) : null;
        })}
        {[72, 77, 82, 87, 92].map((lng) => {
          const p = project(22.0, lng);
          return p ? (
            <line
              key={lng}
              x1={p.x}
              x2={p.x}
              y1={12}
              y2={H - 12}
              stroke="#2e2e34"
              strokeOpacity={0.55}
              strokeDasharray="3 5"
            />
          ) : null;
        })}

        <g className="india-basemap" aria-hidden="true">
          {statePaths.map((st) => (
            <path
              key={st.id}
              d={st.d}
              fill="rgba(32, 33, 44, 0.5)"
              stroke="none"
            />
          ))}
          {internalBordersPath && (
            <path
              d={internalBordersPath}
              fill="none"
              stroke="rgba(163, 156, 255, 0.16)"
              strokeWidth={0.65}
              strokeLinejoin="round"
            />
          )}
          {outerBoundaryPath && (
            <path
              d={outerBoundaryPath}
              fill="none"
              stroke="rgba(61, 196, 138, 0.28)"
              strokeWidth={1.0}
              strokeLinejoin="round"
            />
          )}
        </g>

        {validCities.map((c) => {
          const pt = project(c.latitude, c.longitude);
          if (!pt) return null;
          const { x, y } = pt;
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
                r={r + 5}
                fill={isSelected ? "rgba(163, 156, 255, 0.25)" : "rgba(61, 196, 138, 0.14)"}
              />
              <circle
                cx={x}
                cy={y}
                r={r}
                fill={isSelected ? "#4b3fd1" : "#a39cff"}
                stroke="#edebe6"
                strokeWidth={1.5}
              />
              {["bangalore", "hyderabad", "mumbai", "new delhi", "chennai", "kolkata"].includes(c.normalized_city) && (
                <text
                  x={c.normalized_city === "bangalore" || c.normalized_city === "mumbai" ? x - r - 7 : x + r + 7}
                  y={c.normalized_city === "hyderabad" ? y - r - 5 : y + 4}
                  textAnchor={c.normalized_city === "bangalore" || c.normalized_city === "mumbai" ? "end" : "start"}
                  fontSize="11"
                  fontWeight="600"
                  fill="#edebe6"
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
          <div style={{ marginTop: 4, color: "var(--color-ash)" }}>
            Postings: <strong className="text-iris font-mono">{active.job_count.toLocaleString()}</strong> ({active.share_of_matched_pct}%)
          </div>
          <div className="font-mono" style={{ color: "var(--color-ash)", fontSize: 11 }}>
            {active.latitude}, {active.longitude}
          </div>
          {active.median_salary_lpa != null && (
            <div className="text-ok font-mono" style={{ fontWeight: 600, marginTop: 4 }}>
              Median disclosed: ₹{active.median_salary_lpa} LPA
            </div>
          )}
        </div>
      )}
    </div>
  );
}
