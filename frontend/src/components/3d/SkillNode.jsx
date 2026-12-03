export default function SkillNode({ node, onHover, onLeave, onClick }) {
  return (
    <button
      type="button"
      className="universe-node-btn"
      style={{ left: `${node.x}%`, top: `${node.y}%` }}
      onMouseEnter={() => onHover(node)}
      onMouseLeave={onLeave}
      onFocus={() => onHover(node)}
      onBlur={onLeave}
      onClick={() => onClick(node.skill)}
      aria-label={`Explore ${node.skill} in ${node.domain}`}
    >
      <span className="sat-dot" style={{ background: node.color }} />
      <span>{node.skill}</span>
    </button>
  );
}
