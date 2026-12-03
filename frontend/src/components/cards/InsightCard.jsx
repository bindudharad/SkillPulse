export default function InsightCard({ kicker, title, body }) {
  return (
    <article className="neu-card interactive">
      {kicker && <div className="section-kicker">{kicker}</div>}
      <div className="card-title" style={{ marginBottom: 8 }}>{title}</div>
      <p style={{ margin: 0, fontSize: 13.5, color: "var(--muted)", lineHeight: 1.65 }}>{body}</p>
    </article>
  );
}
