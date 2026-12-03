import { useRef } from "react";
import { computeCardTilt, prefersReducedMotion, supportsFinePointer } from "../../animations/scrollAnimations";

export default function TiltCard({ children, className = "", maxDeg = 2.8 }) {
  const ref = useRef(null);

  const onMove = (e) => {
    if (prefersReducedMotion() || !supportsFinePointer() || !ref.current) return;
    const r = ref.current.getBoundingClientRect();
    const { rotateX, rotateY } = computeCardTilt(e, r, maxDeg);
    ref.current.style.transform = `perspective(950px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-3px)`;
  };

  const onLeave = () => {
    if (ref.current) ref.current.style.transform = "";
  };

  return (
    <div ref={ref} className={className} onPointerMove={onMove} onPointerLeave={onLeave}>
      {children}
    </div>
  );
}
