import {
  AlertTriangle,
  AlertCircle,
  CheckCircle2,
} from "lucide-react";

import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

import type { AlertAnalytics } from "@/types/dashboard";

interface RecentAlertsProps {
  data: AlertAnalytics;
}

export default function RecentAlerts({
  data,
}: RecentAlertsProps) {
  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle>Alert Overview</CardTitle>

          <span className="text-sm text-slate-500">
            {data.total_alerts} total
          </span>
        </div>
      </CardHeader>

      <CardContent className="space-y-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <AlertTriangle className="h-5 w-5 text-red-600" />

            <div>
              <p className="font-medium text-slate-900">
                High Alerts
              </p>

              <p className="text-sm text-slate-500">
                Critical attention required
              </p>
            </div>
          </div>

          <span className="font-semibold text-slate-900">
            {data.high_alerts}
          </span>
        </div>

        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <AlertCircle className="h-5 w-5 text-amber-600" />

            <div>
              <p className="font-medium text-slate-900">
                Medium Alerts
              </p>

              <p className="text-sm text-slate-500">
                Review recommended
              </p>
            </div>
          </div>

          <span className="font-semibold text-slate-900">
            {data.medium_alerts}
          </span>
        </div>

        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <CheckCircle2 className="h-5 w-5 text-green-600" />

            <div>
              <p className="font-medium text-slate-900">
                Low Alerts
              </p>

              <p className="text-sm text-slate-500">
                Low severity
              </p>
            </div>
          </div>

          <span className="font-semibold text-slate-900">
            {data.low_alerts}
          </span>
        </div>

        {data.total_alerts === 0 && (
          <div className="rounded-lg bg-green-50 px-4 py-3 text-sm text-green-700">
            No alerts detected. Your monitored systems are currently clear.
          </div>
        )}
      </CardContent>
    </Card>
  );
}