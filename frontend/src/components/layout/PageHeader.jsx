import DataSourceBadge from "../common/DataSourceBadge";
import PlumbBobMark from "../common/PlumbBobMark";

export default function PageHeader({ kicker, title, description, badge }) {
  const words = String(title || "").split(/\s+/).filter(Boolean);

  return (
    <div className="page-header">
      <div style={{ flex: "1 1 480px" }}>
        {kicker && <div className="section-kicker">{kicker}</div>}
        <h1 className="page-heading" aria-label={title}>
          {words.map((word, idx) => (
            <span className="mask-word-wrap" key={`${word}-${idx}`}>
              <span className="mask-word" style={{ animationDelay: `${idx * 65}ms` }}>
                {word}
              </span>
            </span>
          ))}
        </h1>
        {description && <p className="page-desc rise-in">{description}</p>}
      </div>

      <div style={{ display: "flex", alignItems: "flex-end", gap: 18 }}>
        {badge && <DataSourceBadge text={badge} />}
        <div className="no-print" style={{ marginBottom: -4 }}>
          <PlumbBobMark size={28} lineHeight={22} swinging />
        </div>
      </div>
    </div>
  );
}
