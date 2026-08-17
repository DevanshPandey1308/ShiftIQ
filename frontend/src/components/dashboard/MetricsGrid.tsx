import {
  BrainCircuit,
  Database,
  Bell,
  Activity,
} from "lucide-react";

import MetricCard from "./MetricCard";
import type { DashboardSummary } from "@/types/dashboard";

interface MetricsGridProps {
  data: DashboardSummary;
}

export default function MetricsGrid({
  data,
}: MetricsGridProps) {
  const healthScore =
    data.average_health_score !== null
      ? `${data.average_health_score}%`
      : "N/A";

  return (
    <section className="grid gap-6 sm:grid-cols-2 xl:grid-cols-4">
      <MetricCard
        title="Models"
        value={data.total_models}
        description="Registered ML models"
        icon={BrainCircuit}
      />

      <MetricCard
        title="Datasets"
        value={data.total_datasets}
        description="Available datasets"
        icon={Database}
      />

      <MetricCard
        title="Open Alerts"
        value={data.active_alerts}
        description="Require attention"
        icon={Bell}
      />

      <MetricCard
        title="Health Score"
        value={healthScore}
        description="Overall system health"
        icon={Activity}
      />
    </section>
  );
}