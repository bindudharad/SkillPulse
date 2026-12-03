import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useInView } from "../../hooks/useInView";
import { useReducedMotion } from "../../hooks/useReducedMotion";
import { supportsFinePointer } from "../../animations/scrollAnimations";
import OrbitalRings from "./OrbitalRings";
import SkillNode from "./SkillNode";
import FloatingInsight from "../hero/FloatingInsight";

const UNIVERSE_NODES = [
  { skill: "Python", domain: "Data Science", color: "#547bf3", x: 6, y: 18 },
  { skill: "SQL", domain: "Database", color: "#62cbb8", x: 14, y: 52 },
  { skill: "Java", domain: "Software Dev", color: "#7c9aff", x: 76, y: 34 },
  { skill: "TensorFlow", domain: "AI / ML", color: "#8d79ed", x: 22, y: 4 },
  { skill: "PyTorch", domain: "AI / ML", color: "#8d79ed", x: 74, y: 58 },
  { skill: "AWS", domain: "Cloud", color: "#547bf3", x: 66, y: 78 },
  { skill: "React", domain: "Software Dev", color: "#7c9aff", x: 6, y: 36 },
  { skill: "Docker", domain: "DevOps", color: "#62cbb8", x: 34, y: 84 },
  { skill: "Kubernetes", domain: "DevOps", color: "#62cbb8", x: 54, y: 84 },
  { skill: "Power BI", domain: "Data Science", color: "#547bf3", x: 20, y: 8 },
  { skill: "Pandas", domain: "Data Science", color: "#547bf3", x: 56, y: 10 },
  { skill: "PostgreSQL", domain: "Database", color: "#62cbb8", x: 20, y: 66 },
];

export default function SkillUniverse3D({ topSkill, totalJobs, compact = false }) {
  const navigate = useNavigate();
  const [visRef, inView] = useInView({ threshold: 0.05, once: false });
  const reduced = useReducedMotion();
  const sceneRef = useRef(null);
  const [hoveredNode, setHoveredNode] = useState(null);

  useEffect(() => {
    if (reduced || !inView || !supportsFinePointer()) return undefined;
    const wrap = visRef.current;
    const scene = sceneRef.current;
    if (!wrap || !scene) return undefined;

    let tx = 0;
    let ty = 0;
    let cx = 0;
    let cy = 0;
    let rafId = 0;

    const onMove = (e) => {
      const r = wrap.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width - 0.5;
      const y = (e.clientY - r.top) / r.height - 0.5;
      ty = x * 20;
      tx = -y * 16;
    };
    const onLeave = () => {
      tx = 0;
      ty = 0;
    };
    const tick = () => {
      cx += (tx - cx) * 0.08;
      cy += (ty - cy) * 0.08;
      scene.style.transform = `rotateX(${cx.toFixed(2)}deg) rotateY(${cy.toFixed(2)}deg)`;
      rafId = requestAnimationFrame(tick);
    };

    wrap.addEventListener("pointermove", onMove);
    wrap.addEventListener("pointerleave", onLeave);
    rafId = requestAnimationFrame(tick);

    return () => {
      cancelAnimationFrame(rafId);
      wrap.removeEventListener("pointermove", onMove);
      wrap.removeEventListener("pointerleave", onLeave);
    };
  }, [reduced, inView, visRef]);

  const handleSelectSkill = (skillName) => {
    navigate(`/explorer?skill=${encodeURIComponent(skillName)}`);
  };

  const nodesToShow = compact ? UNIVERSE_NODES.slice(0, 7) : UNIVERSE_NODES;

  return (
    <div
      ref={visRef}
      className="universe-wrap"
      aria-label="Interactive 3D Skill Universe — hover or click any skill node to explore"
    >
      <div className="universe-stage">
        <div className="art-platform" />

        {/* Connecting constellation lines between nodes and central core */}
        <svg
          viewBox="0 0 100 100"
          preserveAspectRatio="none"
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", pointerEvents: "none", zIndex: 1 }}
          aria-hidden="true"
        >
          {nodesToShow.map((n) => (
            <line
              key={n.skill}
              x1={50}
              y1={50}
              x2={n.x + 6}
              y2={n.y + 4}
              stroke={hoveredNode?.skill === n.skill ? "#547bf3" : "rgba(119,131,151,0.22)"}
              strokeWidth={hoveredNode?.skill === n.skill ? 0.6 : 0.3}
              strokeDasharray="1.5 1.5"
            />
          ))}
        </svg>

        <div className="orbital-scene" ref={sceneRef}>
          <OrbitalRings paused={!inView || reduced} />
          <div className="orb-core">
            <span className="orb-core-label">SkillPulse AI</span>
          </div>
        </div>

        {nodesToShow.map((node) => (
          <SkillNode
            key={node.skill}
            node={node}
            onHover={setHoveredNode}
            onLeave={() => setHoveredNode(null)}
            onClick={handleSelectSkill}
          />
        ))}
      </div>

      {hoveredNode ? (
        <div className="universe-hover-card" role="status">
          <div className="section-kicker" style={{ marginBottom: 3 }}>{hoveredNode.domain}</div>
          <strong>{hoveredNode.skill}</strong>
          <div style={{ color: "var(--muted)", marginTop: 3 }}>Click to open full Skill Explorer profile →</div>
        </div>
      ) : (
        <div className="universe-insights">
          {topSkill && (
            <FloatingInsight
              className="label-one"
              label="TOP DEMANDED SKILL"
              value={`${topSkill.skill} (${topSkill.demand_pct}%)`}
              accent="↗"
            />
          )}
          {totalJobs && (
            <FloatingInsight
              className="label-two"
              label="ANALYZED POSTINGS"
              value={`${totalJobs.toLocaleString()} tech jobs`}
              accent="✦"
            />
          )}
        </div>
      )}
    </div>
  );
}
