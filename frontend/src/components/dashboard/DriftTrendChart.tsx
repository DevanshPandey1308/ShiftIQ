import {
  LineChart,
  Line,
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
    <Card>
      <CardHeader>
        <CardTitle>Health Trend</CardTitle>
      </CardHeader>

      <CardContent>
        {chartData.length === 0 ? (
          <div className="flex h-[320px] items-center justify-center">
            <div className="text-center">
              <p className="font-medium text-slate-700">
                No health data available
              </p>

              <p className="mt-1 text-sm text-slate-500">
                Health trend data will appear after batches are processed.
              </p>
            </div>
          </div>
        ) : (
          <div className="h-[320px]">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />

                <XAxis dataKey="batch" />

                <YAxis
                  domain={[0, 100]}
                  allowDecimals={false}
                />

                <Tooltip />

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