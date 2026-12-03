import { useScrollProgress } from "../../hooks/useScrollProgress";

export default function ScrollProgressBar() {
  const progress = useScrollProgress();
  return (
    <div
      className="scroll-progress-bar no-print"
      style={{ transform: `scaleX(${progress})` }}
      aria-hidden="true"
    />
  );
}
