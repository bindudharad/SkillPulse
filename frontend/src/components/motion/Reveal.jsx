import { useInView } from "../../hooks/useInView";
import { useReducedMotion } from "../../hooks/useReducedMotion";

export default function Reveal({ children, delay = 0, className = "" }) {
  const [ref, inView] = useInView({ threshold: 0.12, once: true });
  const reduced = useReducedMotion();
  const visible = reduced || inView;

  return (
    <div
      ref={ref}
      className={`reveal-block ${visible ? "visible" : ""} ${className}`}
      style={reduced ? undefined : { transitionDelay: `${delay}ms` }}
    >
      {children}
    </div>
  );
}
