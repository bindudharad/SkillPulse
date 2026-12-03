import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import EmptyState from "../common/EmptyState";

export default function CityComparisonChart({ data, height = 310 }) {
  if (!data || data.length === 0) return <EmptyState />;
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} margin={{ top: 10, right: 18, left: 6, bottom: 32 }}>
        <CartesianGrid strokeDasharray="4 6" stroke="#d5dce7" />
        <XAxis dataKey="city" angle={-22} textAnchor="end" interval={0} tick={{ fontSize: 11.5, fill: "#202b3b" }} />
        <YAxis tick={{ fontSize: 12, fill: "#778397" }} />
        <Tooltip contentStyle={{ background: "#f4f7fc", border: "1px solid #d5dce7", borderRadius: 12 }} />
        <Bar dataKey="job_count" name="Tech Job Postings" fill="#62cbb8" radius={[8, 8, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}
