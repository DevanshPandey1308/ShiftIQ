import { useEffect, useState } from "react";

import WelcomeBanner from "@/components/dashboard/WelcomeBanner";
import MetricsGrid from "@/components/dashboard/MetricsGrid";
import DriftTrendChart from "@/components/dashboard/DriftTrendChart";
import RecentAlerts from "@/components/dashboard/RecentAlerts";

import { dashboardService } from "@/services/dashboardService";

import type {
  DashboardSummary,
  HealthTrendPoint,
  AlertAnalytics,
} from "@/types/dashboard";

export default function Dashboard() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);

  const [healthTrend, setHealthTrend] =
    useState<HealthTrendPoint[]>([]);

  const [alertAnalytics, setAlertAnalytics] =
    useState<AlertAnalytics | null>(null);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadDashboard = async () => {
      try {
        setLoading(true);
        setError(null);

        const [
          summaryData,
          healthTrendData,
          alertData,
        ] = await Promise.all([
          dashboardService.getSummary(),
          dashboardService.getHealthTrend(),
          dashboardService.getAlertAnalytics(),
        ]);

        setSummary(summaryData);
        setHealthTrend(healthTrendData);
        setAlertAnalytics(alertData);
      } catch (err) {
        console.error("Failed to load dashboard:", err);
        setError("Unable to load dashboard data.");
      } finally {
        setLoading(false);
      }
    };

    loadDashboard();
  }, []);

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <p className="text-sm text-slate-500">
          Loading dashboard...
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <p className="text-sm text-red-600">
          {error}
        </p>
      </div>
    );
  }

  if (!summary || !alertAnalytics) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <p className="text-sm text-slate-500">
          Dashboard data is unavailable.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <WelcomeBanner />

      <MetricsGrid data={summary} />

      <section className="grid gap-6 xl:grid-cols-3">
        <div className="xl:col-span-2">
          <DriftTrendChart data={healthTrend} />
        </div>

        <RecentAlerts data={alertAnalytics} />
      </section>
    </div>
  );
}