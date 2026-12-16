import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import EmptyState from "../common/EmptyState";

export default function DemandBarChart({
  data,
  dataKey = "demand_pct",
  labelKey = "skill",
  color = "#a39cff",
  unit = "%",
  height = 320,
}) {
  if (!data || data.length === 0) return <EmptyState />;
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} layout="vertical" margin={{ top: 6, right: 24, left: 20, bottom: 6 }}>
        <CartesianGrid strokeDasharray="3 5" stroke="#2e2e34" />
        <XAxis type="number" unit={unit} tick={{ fontSize: 11, fill: "#9b9aa1" }} />
        <YAxis type="category" dataKey={labelKey} width={135} tick={{ fontSize: 11.5, fill: "#edebe6" }} />
        <Tooltip
          contentStyle={{ background: "#17171a", border: "1px solid #2e2e34", borderRadius: 10, color: "#edebe6" }}
          formatter={(v) => [`${v}${unit}`, "Demand Share"]}
        />
        <Bar dataKey={dataKey} fill={color} radius={[0, 6, 6, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}
