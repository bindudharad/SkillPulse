import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import EmptyState from "../common/EmptyState";

export default function CityComparisonChart({ data, height = 310 }) {
  if (!data || data.length === 0) return <EmptyState />;
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} margin={{ top: 10, right: 18, left: 6, bottom: 32 }}>
        <CartesianGrid strokeDasharray="3 5" stroke="#2e2e34" />
        <XAxis dataKey="city" angle={-22} textAnchor="end" interval={0} tick={{ fontSize: 11, fill: "#edebe6" }} />
        <YAxis tick={{ fontSize: 11, fill: "#9b9aa1" }} />
        <Tooltip contentStyle={{ background: "#17171a", border: "1px solid #2e2e34", borderRadius: 10, color: "#edebe6" }} />
        <Bar dataKey="job_count" name="Tech Job Postings" fill="#3dc48a" radius={[6, 6, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}
