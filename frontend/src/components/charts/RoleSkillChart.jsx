import DemandBarChart from "./DemandBarChart";

export default function RoleSkillChart({ data }) {
  return (
    <DemandBarChart
      data={data}
      dataKey="role_skill_demand_pct"
      labelKey="skill"
      color="#8d79ed"
      unit="%"
      height={340}
    />
  );
}
