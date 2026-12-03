import { useRef } from "react";
import { Link } from "react-router-dom";
import { prefersReducedMotion, supportsFinePointer } from "../../animations/scrollAnimations";

export default function MagneticButton({ to, onClick, className = "primary-btn", children }) {
  const ref = useRef(null);

  const handleMove = (e) => {
    if (prefersReducedMotion() || !supportsFinePointer() || !ref.current) return;
    const r = ref.current.getBoundingClientRect();
    const dx = ((e.clientX - r.left) / r.width - 0.5) * 8;
    const dy = ((e.clientY - r.top) / r.height - 0.5) * 6;
    ref.current.style.transform = `translate3d(${dx.toFixed(1)}px, ${dy.toFixed(1)}px, 0)`;
  };

  const handleLeave = () => {
    if (ref.current) ref.current.style.transform = "";
  };

  if (to) {
    return (
      <Link ref={ref} to={to} className={className} onPointerMove={handleMove} onPointerLeave={handleLeave}>
        {children}
      </Link>
    );
  }
  return (
    <button ref={ref} type="button" className={className} onClick={onClick} onPointerMove={handleMove} onPointerLeave={handleLeave}>
      {children}
    </button>
  );
}
