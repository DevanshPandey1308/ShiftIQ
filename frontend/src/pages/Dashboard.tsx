import { useEffect, useState } from "react";
import { AlertTriangle, RefreshCw } from "lucide-react";

import DriftTrendChart from "@/components/dashboard/DriftTrendChart";
import MetricsGrid from "@/components/dashboard/MetricsGrid";
import QuickActions from "@/components/dashboard/QuickActions";
import RecentAlerts from "@/components/dashboard/RecentAlerts";
import RecentDriftReports from "@/components/dashboard/RecentDriftReports";
import WelcomeBanner from "@/components/dashboard/WelcomeBanner";
import { alertService, type Alert } from "@/services/alertService";
import { dashboardService } from "@/services/dashboardService";
import { driftReportService } from "@/services/driftReportService";
import { batchService } from "@/services/batchService";
import { modelService } from "@/services/modelService";
import { getSessionUser } from "@/lib/session";
import type { AlertAnalytics, DashboardSummary, HealthTrendPoint } from "@/types/dashboard";
import type { DriftReport } from "@/types/driftReport";

export default function Dashboard() {
  const user = getSessionUser();
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [healthTrend, setHealthTrend] = useState<HealthTrendPoint[]>([]);
  const [alertAnalytics, setAlertAnalytics] = useState<AlertAnalytics | null>(null);
  const [reports, setReports] = useState<DriftReport[]>([]);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [modelCount, setModelCount] = useState<number | null>(null);
  const [activeBatchCount, setActiveBatchCount] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [reportsLoading, setReportsLoading] = useState(true);
  const [alertsLoading, setAlertsLoading] = useState(true);
  const [reportsError, setReportsError] = useState(false);
  const [alertsError, setAlertsError] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    async function loadDashboard() {
      try {
        setLoading(true);
        setError(null);
        const [summaryData, healthTrendData, alertData] = await Promise.all([
          dashboardService.getSummary(),
          dashboardService.getHealthTrend(),
          dashboardService.getAlertAnalytics(),
        ]);
        if (!active) return;
        setSummary(summaryData);
        setHealthTrend(healthTrendData);
        setAlertAnalytics(alertData);
      } catch (requestError) {
        console.error("Failed to load dashboard:", requestError);
        if (active) setError("Unable to load dashboard data.");
      } finally {
        if (active) setLoading(false);
      }
    }

    async function loadReports() {
      try {
        setReportsLoading(true);
        setReportsError(false);
        const reportData = await driftReportService.getAll();
        if (active) setReports(reportData);
      } catch (requestError) {
        console.error("Failed to load recent drift reports:", requestError);
        if (active) setReportsError(true);
      } finally {
        if (active) setReportsLoading(false);
      }
    }

    async function loadAlerts() {
      try {
        setAlertsLoading(true);
        setAlertsError(false);
        const alertData = await alertService.getAll();
        if (active) setAlerts(alertData);
      } catch (requestError) {
        console.error("Failed to load recent alerts:", requestError);
        if (active) setAlertsError(true);
      } finally {
        if (active) setAlertsLoading(false);
      }
    }

    async function loadKpis() {
      try {
        const [models, batches] = await Promise.all([modelService.getAll(), batchService.getAll()]);
        if (!active) return;
        setModelCount(models.length);
        setActiveBatchCount(batches.filter((batch) => !["completed", "failed"].includes(batch.status.toLowerCase())).length);
      } catch (requestError) {
        console.error("Failed to load dashboard KPIs:", requestError);
      }
    }

    void loadDashboard();
    void loadReports();
    void loadAlerts();
    void loadKpis();
    return () => { active = false; };
  }, []);

  if (loading) return <div className="flex min-h-[60vh] flex-col items-center justify-center gap-3 text-muted-foreground"><RefreshCw className="size-5 animate-spin text-primary" /><p className="text-sm">Loading your monitoring workspace…</p></div>;
  if (error) return <div className="flex min-h-[60vh] flex-col items-center justify-center gap-3 text-center"><AlertTriangle className="size-8 text-destructive" /><p className="font-medium text-foreground">Dashboard unavailable</p><p className="text-sm text-muted-foreground">{error}</p></div>;
  if (!summary || !alertAnalytics) return <div className="flex min-h-[60vh] items-center justify-center text-sm text-muted-foreground">Dashboard data is unavailable.</div>;

  return <div className="space-y-4 lg:space-y-5"><WelcomeBanner userName={user.name} /><MetricsGrid modelCount={modelCount} activeBatchCount={activeBatchCount} reportCount={reportsLoading || reportsError ? null : reports.length} openAlertCount={alertsLoading || alertsError ? null : alerts.filter((alert) => !alert.is_resolved).length} /><section className="grid gap-4 xl:grid-cols-3 [&_[data-slot=card]]:!ring-0 [&_[data-slot=card]]:bg-[var(--card)] [&_[data-slot=card]]:shadow-md [&_[data-slot=card]]:shadow-slate-950/[0.06]"><div className="xl:col-span-2"><DriftTrendChart data={healthTrend} /></div><RecentAlerts data={alertAnalytics} alerts={alerts} loading={alertsLoading} error={alertsError} /></section><section className="grid gap-4 xl:grid-cols-5 [&_[data-slot=card]]:!ring-0 [&_[data-slot=card]]:bg-[var(--card)] [&_[data-slot=card]]:shadow-md [&_[data-slot=card]]:shadow-slate-950/[0.06]"><div className="xl:col-span-3"><RecentDriftReports reports={reports} loading={reportsLoading} error={reportsError} /></div><div className="xl:col-span-2"><QuickActions /></div></section></div>;
}
