import { AlertTriangle } from "lucide-react";

export default function ErrorState({ message, onRetry }) {
  return (
    <div className="state-panel error" role="alert">
      <AlertTriangle size={18} />
      <span>{message || "Unable to connect to SkillPulse Flask API."}</span>
      {onRetry && (
        <button type="button" className="secondary-btn" onClick={onRetry}>
          Retry
        </button>
      )}
    </div>
  );
}
