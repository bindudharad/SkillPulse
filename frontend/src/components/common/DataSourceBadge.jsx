import { ShieldCheck } from "lucide-react";

export default function DataSourceBadge({ text }) {
  return (
    <div className="source-badge">
      <ShieldCheck size={14} color="var(--mint-deep)" />
      <span>{text}</span>
    </div>
  );
}
