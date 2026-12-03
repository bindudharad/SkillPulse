/* Scroll parallax & pointer-tilt helpers with automatic reduced-motion and fine-pointer guards */

export function supportsFinePointer() {
  if (typeof window === "undefined" || !window.matchMedia) return false;
  return window.matchMedia("(pointer: fine)").matches;
}

export function prefersReducedMotion() {
  if (typeof window === "undefined" || !window.matchMedia) return false;
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

export function computeCardTilt(event, rect, maxDeg = 3.2) {
  const x = (event.clientX - rect.left) / rect.width - 0.5;
  const y = (event.clientY - rect.top) / rect.height - 0.5;
  return {
    rotateX: Number((-y * maxDeg * 2).toFixed(2)),
    rotateY: Number((x * maxDeg * 2).toFixed(2)),
  };
}
