import { useEffect, useState } from "react";
import { fetchMetadata } from "../api/client";
import PageHeader from "../components/layout/PageHeader";
import Loading from "../components/common/Loading";
import ErrorState from "../components/common/ErrorState";

export default function DataSources() {
  const [meta, setMeta] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchMetadata()
      .then(setMeta)
      .catch((err) => setError(err?.response?.data?.error || err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Loading />;
  if (error) return <ErrorState message={error} />;
  if (!meta) return null;

  return (
    <div className="page-stack">
      <PageHeader
        kicker="Data Governance & Provenance"
        title="Data Sources & Methodology"
        description={meta.privacy_governance}
        badge={meta.data_coverage_period}
      />

      <article className="neu-card">
        <div className="card-head">
          <div>
            <div className="card-title">Verified & Audited Datasets</div>
            <div className="card-sub">Incompatible sources are analyzed independently — never concatenated into synthetic time series</div>
          </div>
        </div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr><th>Dataset</th><th>Records</th><th>Scope</th><th>Licence & Attribution</th></tr>
            </thead>
            <tbody>
              {meta.datasets.map((d) => (
                <tr key={d.name}>
                  <td><strong>{d.name}</strong></td>
                  <td>{d.records.toLocaleString()}</td>
                  <td>{d.scope}</td>
                  <td>{d.licence}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </article>

      <article className="neu-card">
        <div className="card-head">
          <div>
            <div className="card-title">Methodological Limitations</div>
            <div className="card-sub">Transparent academic reporting of data constraints</div>
          </div>
        </div>
        <ul style={{ margin: 0, paddingLeft: 20, color: "var(--muted)", lineHeight: 1.8, fontSize: 14 }}>
          {meta.limitations.map((lim, i) => (
            <li key={i}>{lim}</li>
          ))}
        </ul>
      </article>
    </div>
  );
}
