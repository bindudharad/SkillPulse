import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import EmptyState from "../common/EmptyState";

export default function DemandBarChart({
  data,
  dataKey = "demand_pct",
  labelKey = "skill",
  color = "#547bf3",
  unit = "%",
  height = 320,
}) {
  if (!data || data.length === 0) return <EmptyState />;
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} layout="vertical" margin={{ top: 6, right: 24, left: 20, bottom: 6 }}>
        <CartesianGrid strokeDasharray="4 6" stroke="#d5dce7" />
        <XAxis type="number" unit={unit} tick={{ fontSize: 12, fill: "#778397" }} />
        <YAxis type="category" dataKey={labelKey} width={135} tick={{ fontSize: 12, fill: "#202b3b" }} />
        <Tooltip
          contentStyle={{ background: "#f4f7fc", border: "1px solid #d5dce7", borderRadius: 12, color: "#202b3b" }}
          formatter={(v) => [`${v}${unit}`, "Demand Share"]}
        />
        <Bar dataKey={dataKey} fill={color} radius={[0, 8, 8, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}
