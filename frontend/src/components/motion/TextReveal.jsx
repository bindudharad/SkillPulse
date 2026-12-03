import { useInView } from "../../hooks/useInView";
import { useReducedMotion } from "../../hooks/useReducedMotion";

/**
 * Masked line-by-line kinetic typography reveal.
 * Preserves full screen-reader accessibility via aria-label and zero layout shift.
 */
export default function TextReveal({
  lines,
  as: Tag = "h2",
  className = "",
  staggerMs = 110,
  initialDelayMs = 60,
}) {
  const [ref, inView] = useInView({ threshold: 0.1, once: true });
  const reduced = useReducedMotion();
  const visible = reduced || inView;
  const fullText = lines.map((l) => (typeof l === "string" ? l : l.text)).join(" ");

  return (
    <Tag ref={ref} className={className} aria-label={fullText}>
      {lines.map((line, idx) => {
        const text = typeof line === "string" ? line : line.text;
        const accent = typeof line === "object" && line.accent;
        return (
          <span key={idx} className="text-reveal-line-wrap" aria-hidden="true">
            <span
              className={`text-reveal-line ${visible ? "visible" : ""} ${accent ? "gradient-text" : ""}`}
              style={reduced ? undefined : { transitionDelay: `${initialDelayMs + idx * staggerMs}ms` }}
            >
              {text}
            </span>
          </span>
        );
      })}
    </Tag>
  );
}
