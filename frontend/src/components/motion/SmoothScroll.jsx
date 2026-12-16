import { useEffect } from "react";
import { useReducedMotion } from "../../hooks/useReducedMotion";

/**
 * Lightweight Lenis-inspired smooth momentum wheel scrolling for desktop fine pointers.
 * Respects prefers-reduced-motion, native anchor jumps, and nested scrollable containers.
 */
export default function SmoothScroll() {
  const reduced = useReducedMotion();

  useEffect(() => {
    if (reduced) return undefined;
    if (typeof window === "undefined") return undefined;
    const isFinePointer = window.matchMedia?.("(pointer: fine)")?.matches;
    if (!isFinePointer) return undefined;

    let currentY = window.scrollY;
    let targetY = window.scrollY;
    let rafId = 0;
    let running = false;

    const maxScroll = () =>
      Math.max(0, document.documentElement.scrollHeight - window.innerHeight);

    const hasScrollableParent = (el, deltaY) => {
      let node = el;
      while (node && node !== document.body && node !== document.documentElement) {
        const style = window.getComputedStyle(node);
        const overflowY = style.overflowY;
        if ((overflowY === "auto" || overflowY === "scroll") && node.scrollHeight > node.clientHeight) {
          const atTop = node.scrollTop <= 0 && deltaY < 0;
          const atBottom = node.scrollTop + node.clientHeight >= node.scrollHeight - 1 && deltaY > 0;
          if (!atTop && !atBottom) return true;
        }
        node = node.parentElement;
      }
      return false;
    };

    const tick = () => {
      const diff = targetY - currentY;
      if (Math.abs(diff) < 0.45) {
        currentY = targetY;
        window.scrollTo(0, currentY);
        running = false;
        rafId = 0;
        return;
      }
      currentY += diff * 0.1;
      window.scrollTo(0, currentY);
      rafId = requestAnimationFrame(tick);
    };

    const onWheel = (e) => {
      if (e.ctrlKey || e.metaKey || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
      if (hasScrollableParent(e.target, e.deltaY)) return;
      e.preventDefault();
      if (!running) {
        currentY = window.scrollY;
        targetY = window.scrollY;
      }
      targetY = Math.max(0, Math.min(maxScroll(), targetY + e.deltaY * 1.05));
      if (!running) {
        running = true;
        rafId = requestAnimationFrame(tick);
      }
    };

    const syncNativeScroll = () => {
      if (!running) {
        currentY = window.scrollY;
        targetY = window.scrollY;
      }
    };

    window.addEventListener("wheel", onWheel, { passive: false });
    window.addEventListener("scroll", syncNativeScroll, { passive: true });
    return () => {
      window.removeEventListener("wheel", onWheel);
      window.removeEventListener("scroll", syncNativeScroll);
      if (rafId) cancelAnimationFrame(rafId);
    };
  }, [reduced]);

  return null;
}
