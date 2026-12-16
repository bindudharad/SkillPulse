import { useInView } from "../../hooks/useInView";
import { useReducedMotion } from "../../hooks/useReducedMotion";

export default function Reveal({ children, delay = 0, variant = "up", className = "" }) {
  const [ref, inView] = useInView({ threshold: 0.08, rootMargin: "0px 0px -30px 0px", once: true });
  const reduced = useReducedMotion();
  const visible = reduced || inView;

  return (
    <div
      ref={ref}
      className={`reveal-block reveal-${variant} ${visible ? "visible" : ""} ${className}`}
      style={reduced ? undefined : { transitionDelay: `${delay}ms` }}
    >
      {children}
    </div>
  );
}
