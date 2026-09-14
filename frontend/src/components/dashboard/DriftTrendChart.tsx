import {
  LineChart,
  Line,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";

import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

import type { HealthTrendPoint } from "@/types/dashboard";

interface DriftTrendChartProps {
  data: HealthTrendPoint[];
}

export default function DriftTrendChart({
  data,
}: DriftTrendChartProps) {
  const chartData = data
    .filter((point) => point.health_score !== null)
    .map((point) => ({
      batch: `Batch ${point.batch_id}`,
      score: point.health_score as number,
    }));

  return (
    <Card className="h-full !ring-0 shadow-md shadow-slate-950/[0.06]">
      <CardHeader className="flex-row items-start justify-between">
        <div><CardTitle className="text-lg font-semibold">Health trend</CardTitle><p className="mt-1 text-sm text-muted-foreground">Health scores across completed batches.</p></div>
        <span className="rounded-full bg-primary/10 px-2.5 py-1 text-xs font-semibold text-primary">0–100 score</span>
      </CardHeader>

      <CardContent>
        {chartData.length === 0 ? (
          <div className="flex h-[230px] items-center justify-center">
            <div className="text-center">
              <p className="font-medium text-foreground">
                No health data available
              </p>

              <p className="mt-1 text-sm text-muted-foreground">
                Health trend data will appear after batches are processed.
              </p>
            </div>
          </div>
        ) : (
          <div className="h-[210px] sm:h-[230px]">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData} margin={{ top: 12, right: 8, left: -18, bottom: 0 }}>
                <defs><linearGradient id="healthArea" x1="0" x2="0" y1="0" y2="1"><stop offset="0%" stopColor="#2563eb" stopOpacity={0.32} /><stop offset="70%" stopColor="#60a5fa" stopOpacity={0.1} /><stop offset="100%" stopColor="#60a5fa" stopOpacity={0} /></linearGradient></defs>
                <CartesianGrid stroke="currentColor" strokeOpacity={0.1} strokeDasharray="3 5" vertical={false} />

                <XAxis dataKey="batch" tick={{ fill: "currentColor", fontSize: 12 }} tickLine={false} axisLine={false} />

                <YAxis
                  domain={[0, 100]}
                  allowDecimals={false}
                  tick={{ fill: "currentColor", fontSize: 12 }} tickLine={false} axisLine={false}
                />

                <Tooltip contentStyle={{ borderRadius: 12, border: "1px solid rgba(148,163,184,.25)", boxShadow: "0 10px 25px rgba(15,23,42,.12)" }} />
                <Area type="monotone" dataKey="score" stroke="none" fill="url(#healthArea)" />

                <Line
                  type="monotone"
                  dataKey="score"
                  stroke="#2563eb"
                  strokeWidth={3}
                  dot={{ r: 4 }}
                  activeDot={{ r: 6 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
