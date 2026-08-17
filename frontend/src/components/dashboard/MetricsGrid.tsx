import {
  BrainCircuit,
  Bell,
  Activity,
  FileBarChart2,
} from "lucide-react";

import MetricCard from "./MetricCard";
interface MetricsGridProps {
  modelCount: number | null;
  activeBatchCount: number | null;
  reportCount: number | null;
  openAlertCount: number | null;
}

export default function MetricsGrid({
  modelCount,
  activeBatchCount,
  reportCount,
  openAlertCount,
}: MetricsGridProps) {
  return (
    <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <MetricCard
        title="Total models"
        value={modelCount ?? "—"}
        description="Registered ML models"
        icon={BrainCircuit}
      />

      <MetricCard
        title="Active batches"
        value={activeBatchCount ?? "—"}
        description="Queued or processing"
        icon={Activity}
      />

      <MetricCard
        title="Drift reports"
        value={reportCount ?? "—"}
        description="Completed analyses"
        icon={FileBarChart2}
      />

      <MetricCard
        title="Open alerts"
        value={openAlertCount ?? "—"}
        description="Require attention"
        icon={Bell}
      />
    </section>
  );
}
