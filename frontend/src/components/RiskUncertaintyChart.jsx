import { ComposedChart, Area, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

function formatTime(iso) {
  return new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

export default function RiskUncertaintyChart({ data }) {
  const chartData = data.map((d) => {
    const low = Math.max(0, d.spoilage_risk - d.uncertainty);
    const high = Math.min(1, d.spoilage_risk + d.uncertainty);
    return {
      time: formatTime(d.timestamp),
      risk: d.spoilage_risk,
      bandLow: low,
      bandHeight: high - low, // stacked on top of bandLow to visually span [low, high]
    };
  });

  return (
    <ResponsiveContainer width="100%" height={280}>
      <ComposedChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="time" />
        <YAxis domain={[0, 1]} tickFormatter={(v) => `${Math.round(v * 100)}%`} />
        <Tooltip formatter={(value, name) => name === "risk" ? [`${Math.round(value * 100)}%`, "Spoilage Risk"] : [value, name]} />
        <Area dataKey="bandLow" stackId="band" stroke="none" fill="transparent" />
        <Area dataKey="bandHeight" stackId="band" stroke="none" fill="#f59e0b" fillOpacity={0.25} name="Uncertainty range" />
        <Line dataKey="risk" stroke="#dc2626" strokeWidth={2} dot={{ r: 3 }} name="risk" />
      </ComposedChart>
    </ResponsiveContainer>
  );
}