import { useEffect, useRef } from "react";
import FloatingInsight from "./FloatingInsight";

const SATELLITES = [
  { label: "Python", cls: "sat-python", color: "#547bf3" },
  { label: "ML", cls: "sat-ml", color: "#8d79ed" },
  { label: "SQL", cls: "sat-sql", color: "#62cbb8" },
  { label: "Cloud", cls: "sat-cloud", color: "#7c9aff" },
  { label: "AI", cls: "sat-ai", color: "#8d79ed" },
  { label: "DevOps", cls: "sat-devops", color: "#62cbb8" },
];

export default function OrbitalSkillVisual({ topSkill, totalJobs }) {
  const wrapRef = useRef(null);
  const sceneRef = useRef(null);

  useEffect(() => {
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduceMotion) return;

    const wrap = wrapRef.current;
    const scene = sceneRef.current;
    if (!wrap || !scene) return;

    let targetX = 0;
    let targetY = 0;
    let currentX = 0;
    let currentY = 0;
    let rafId = 0;

    const onMove = (e) => {
      const r = wrap.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width - 0.5;
      const y = (e.clientY - r.top) / r.height - 0.5;
      targetY = x * 20;
      targetX = -y * 16;
    };

    const onLeave = () => {
      targetX = 0;
      targetY = 0;
    };

    const tick = () => {
      currentX += (targetX - currentX) * 0.08;
      currentY += (targetY - currentY) * 0.08;
      scene.style.transform = `rotateX(${currentX}deg) rotateY(${currentY}deg)`;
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
  }, []);

  return (
    <div
      className="hero-art-wrap"
      ref={wrapRef}
      aria-label="Interactive three-dimensional skill intelligence orbital sculpture"
    >
      <div className="art-platform" />
      <div className="orbital-scene" ref={sceneRef}>
        <div className="ring" />
        <div className="ring r2" />
        <div className="ring r3" />
        <div className="orb-core">
          <span className="orb-core-label">Data Science</span>
        </div>
        {SATELLITES.map((s) => (
          <div key={s.label} className={`skill-satellite ${s.cls}`}>
            <span className="sat-dot" style={{ background: s.color }} />
            {s.label}
          </div>
        ))}
      </div>
      <FloatingInsight
        className="label-one"
        label="TOP DEMANDED SKILL"
        value={topSkill ? `${topSkill.skill} (${topSkill.demand_pct}%)` : "Loading..."}
        accent={topSkill ? "↗" : ""}
      />
      <FloatingInsight
        className="label-two"
        label="CURATED TECH SAMPLE"
        value={totalJobs ? `${totalJobs.toLocaleString()} postings` : "Connecting API..."}
        accent="✦"
      />
    </div>
  );
}
