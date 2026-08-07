import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";

function formatTime(iso) {
  return new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

export default function TrendChart({ data }) {
  const chartData = data.map((d) => ({
    time: formatTime(d.timestamp),
    temperature: d.temperature_c ?? d.temperature,
    humidity: d.humidity_pct ?? d.humidity,
  }));

  return (
    <ResponsiveContainer width="100%" height={280}>
      <LineChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="time" />
        <YAxis yAxisId="temp" label={{ value: "Â°C", position: "insideLeft" }} />
        <YAxis yAxisId="humidity" orientation="right" label={{ value: "%", position: "insideRight" }} />
        <Tooltip />
        <Legend />
        <Line yAxisId="temp" dataKey="temperature" stroke="#0ea5e9" strokeWidth={2} dot={{ r: 3 }} />
        <Line yAxisId="humidity" dataKey="humidity" stroke="#22c55e" strokeWidth={2} dot={{ r: 3 }} />
      </LineChart>
    </ResponsiveContainer>
  );
}
