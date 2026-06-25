import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend } from "recharts";
import { Stats } from "@/lib/api";

const COLORS: Record<string, string> = {
  positive: "#16a34a",
  negative: "#dc2626",
  neutral: "#9ca3af",
};

const LABELS: Record<string, string> = {
  positive: "Positivo",
  negative: "Negativo",
  neutral: "Neutro",
};

interface SentimentChartProps {
  stats: Stats;
}

export function SentimentChart({ stats }: SentimentChartProps) {
  const data = Object.entries(stats.by_sentiment)
    .filter(([, v]) => v > 0)
    .map(([key, value]) => ({ name: LABELS[key] ?? key, value, key }));

  if (data.length === 0) {
    return (
      <div className="flex items-center justify-center h-40 text-xs text-gray-400">
        Sin datos de sentimiento aún
      </div>
    );
  }

  return (
    <ResponsiveContainer width="100%" height={180}>
      <PieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          innerRadius={48}
          outerRadius={72}
          paddingAngle={3}
          dataKey="value"
        >
          {data.map((entry) => (
            <Cell key={entry.key} fill={COLORS[entry.key] ?? "#9ca3af"} />
          ))}
        </Pie>
        <Tooltip
          formatter={(value: number) => [value, "menciones"]}
          contentStyle={{ fontSize: 12, borderRadius: 8, border: "1px solid #e5e7eb" }}
        />
        <Legend
          iconType="circle"
          iconSize={8}
          formatter={(value) => <span style={{ fontSize: 12, color: "#6b7280" }}>{value}</span>}
        />
      </PieChart>
    </ResponsiveContainer>
  );
}
