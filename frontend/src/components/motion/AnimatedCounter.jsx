import { useEffect, useRef, useState } from "react";
import { useInView } from "../../hooks/useInView";
import { useReducedMotion } from "../../hooks/useReducedMotion";

/**
 * Counts up from 0 to a real API numeric value once when entering the viewport.
 * Never replays on unrelated React re-renders; respects prefers-reduced-motion.
 */
export default function AnimatedCounter({ value, prefix = "", suffix = "", decimals = 0, durationMs = 900 }) {
  const [ref, inView] = useInView({ threshold: 0.2, once: true });
  const reduced = useReducedMotion();
  const [display, setDisplay] = useState(0);
  const lastAnimatedRef = useRef(null);

  useEffect(() => {
    if (value == null || Number.isNaN(Number(value))) return;
    const target = Number(value);

    if (reduced) {
      setDisplay(target);
      lastAnimatedRef.current = target;
      return;
    }
    if (!inView || lastAnimatedRef.current === target) return;

    lastAnimatedRef.current = target;
    let start = null;
    let rafId = 0;

    const step = (ts) => {
      if (!start) start = ts;
      const elapsed = ts - start;
      const progress = Math.min(1, elapsed / durationMs);
      // Cubic ease-out
      const eased = 1 - Math.pow(1 - progress, 3);
      setDisplay(target * eased);
      if (progress < 1) {
        rafId = requestAnimationFrame(step);
      } else {
        setDisplay(target);
      }
    };

    rafId = requestAnimationFrame(step);
    return () => cancelAnimationFrame(rafId);
  }, [value, inView, reduced, durationMs]);

  if (value == null || Number.isNaN(Number(value))) return <span>—</span>;

  const formatted =
    decimals > 0
      ? Number(display).toFixed(decimals)
      : Math.round(display).toLocaleString();

  return (
    <span ref={ref}>
      {prefix}
      {formatted}
      {suffix}
    </span>
  );
}
