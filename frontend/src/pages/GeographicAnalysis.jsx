import { useEffect, useState, useCallback } from "react";
import { fetchGeography, fetchGeographySkills } from "../api/client";
import PageHeader from "../components/layout/PageHeader";
import IndiaCityMap from "../components/charts/IndiaCityMap";
import DemandBarChart from "../components/charts/DemandBarChart";
import CityComparisonChart from "../components/charts/CityComparisonChart";
import Loading from "../components/common/Loading";
import ErrorState from "../components/common/ErrorState";

export default function GeographicAnalysis() {
  const [geo, setGeo] = useState(null);
  const [selectedCity, setSelectedCity] = useState("bangalore");
  const [citySkills, setCitySkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(() => {
    setLoading(true);
    setError("");
    fetchGeography({ limit: 30 })
      .then(setGeo)
      .catch((err) => setError(err?.response?.data?.error || err.message))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  useEffect(() => {
    if (!selectedCity) return;
    fetchGeographySkills({ city: selectedCity, limit: 12 })
      .then((res) => setCitySkills(res.items || []))
      .catch(() => setCitySkills([]));
  }, [selectedCity]);

  if (loading) return <Loading />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!geo) return null;

  const cities = geo.items || [];
  const states = geo.states || [];

  return (
    <div className="page-stack">
      <PageHeader
        kicker="Geographic Intelligence"
        title="India's Technology Skill Landscape"
        description={`Verified WGS84 coordinates from city-coords.json across ${geo.total_matched_jobs.toLocaleString()} matched tech postings (ambiguous multi-state cities excluded from forced matching).`}
        badge="Denominator: City-specific eligible postings"
      />

      <div className="filter-bar no-print">
        <div className="filter-field" style={{ minWidth: 260 }}>
          <label htmlFor="geo-city-select">Inspect City Skill Demand</label>
          <select
            id="geo-city-select"
            className="neu-select"
            value={selectedCity}
            onChange={(e) => setSelectedCity(e.target.value)}
          >
            {cities.map((c) => (
              <option key={`${c.normalized_city}-${c.state}`} value={c.normalized_city}>
                {c.city} ({c.state}) — {c.job_count.toLocaleString()} postings
              </option>
            ))}
          </select>
        </div>
      </div>

      <section className="analytics-grid">
        <article className="neu-card">
          <div className="card-head">
            <div>
              <div className="card-title">Geocoded City Distribution</div>
              <div className="card-sub">Coordinate-based job-location visualization across verified WGS84 lat/lng markers over India state boundaries</div>
            </div>
          </div>
          <IndiaCityMap cities={cities} selectedCity={selectedCity} onSelectCity={setSelectedCity} />
        </article>

        <article className="neu-card">
          <div className="card-head">
            <div>
              <div className="card-title">Top Skills in {selectedCity.toUpperCase()}</div>
              <div className="card-sub">Demand % calculated using {selectedCity.toUpperCase()}&apos;s own eligible posting total</div>
            </div>
          </div>
          <DemandBarChart data={citySkills} dataKey="city_skill_demand_pct" labelKey="skill" color="#62cbb8" height={360} />
        </article>
      </section>

      <section className="analytics-grid">
        <article className="neu-card">
          <div className="card-head">
            <div>
              <div className="card-title">Top 10 Technology Cities</div>
              <div className="card-sub">Matched tech posting volume across India</div>
            </div>
          </div>
          <CityComparisonChart data={cities.slice(0, 10)} />
        </article>

        <article className="neu-card">
          <div className="card-head">
            <div>
              <div className="card-title">State-Level Hiring Concentration</div>
              <div className="card-sub">Matched postings and median disclosed salary by state</div>
            </div>
          </div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr><th>State / UT</th><th>Postings</th><th>Share %</th><th>Median LPA</th></tr>
              </thead>
              <tbody>
                {states.slice(0, 10).map((s) => (
                  <tr key={s.state}>
                    <td><strong>{s.state}</strong></td>
                    <td>{s.job_count.toLocaleString()}</td>
                    <td>{s.share_pct}%</td>
                    <td>{s.median_salary_lpa != null ? `₹${s.median_salary_lpa}` : "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </article>
      </section>
    </div>
  );
}
