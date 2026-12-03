import DataSourceBadge from "../common/DataSourceBadge";

export default function PageHeader({ kicker, title, description, badge }) {
  return (
    <div className="page-header">
      <div>
        {kicker && <div className="section-kicker">{kicker}</div>}
        <h1 className="page-heading">{title}</h1>
        {description && <p className="page-desc">{description}</p>}
      </div>
      {badge && <DataSourceBadge text={badge} />}
    </div>
  );
}
