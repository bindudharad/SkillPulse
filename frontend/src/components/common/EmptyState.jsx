export default function EmptyState({ message = "No matching records found for the selected filters." }) {
  return <div className="state-panel">{message}</div>;
}
