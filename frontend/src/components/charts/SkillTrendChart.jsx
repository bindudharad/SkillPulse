import { LineChart, Line, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer, CartesianGrid } from "recharts";
import EmptyState from "../common/EmptyState";

const PALETTE = ["#547bf3", "#8d79ed", "#62cbb8", "#7c9aff", "#d18b78"];

export default function SkillTrendChart({ snapshots, selectedSkills }) {
  if (!snapshots || snapshots.length === 0 || !selectedSkills || selectedSkills.length === 0) {
    return <EmptyState message="Select at least one skill to compare Jobspiq snapshots." />;
  }

  // Transform 2-point snapshot comparison into [{ date: '2026-10-18', Python: 29.4, ... }, { date: '2026-11-01', ... }]
  const octRow = { snapshot: "2026-10-18 (30d window)" };
  const novRow = { snapshot: "2026-11-01 (30d window)" };
  selectedSkills.forEach((sk) => {
    const match = snapshots.find((s) => s.skill === sk);
    if (match) {
      octRow[sk] = match.share_pct_2026_10_18;
      novRow[sk] = match.share_pct_2026_11_01;
    }
  });
  const chartData = [octRow, novRow];

  return (
    <ResponsiveContainer width="100%" height={330}>
      <LineChart data={chartData} margin={{ top: 14, right: 28, left: 10, bottom: 10 }}>
        <CartesianGrid strokeDasharray="4 6" stroke="#d5dce7" />
        <XAxis dataKey="snapshot" tick={{ fontSize: 12, fill: "#202b3b" }} />
        <YAxis unit="%" tick={{ fontSize: 12, fill: "#778397" }} />
        <Tooltip
          contentStyle={{ background: "#f4f7fc", border: "1px solid #d5dce7", borderRadius: 12 }}
          formatter={(v) => [`${v}%`, "Share of India Tech Jobs"]}
        />
        <Legend />
        {selectedSkills.map((sk, idx) => (
          <Line
            key={sk}
            type="monotone"
            dataKey={sk}
            stroke={PALETTE[idx % PALETTE.length]}
            strokeWidth={3}
            dot={{ r: 5, fill: "#ffffff", strokeWidth: 3 }}
            activeDot={{ r: 7 }}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}
