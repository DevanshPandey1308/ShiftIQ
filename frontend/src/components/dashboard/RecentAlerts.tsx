import { AlertCircle, AlertTriangle, ArrowRight, CheckCircle2, RefreshCw } from "lucide-react";
import { Link } from "react-router-dom";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { Alert } from "@/services/alertService";
import type { AlertAnalytics } from "@/types/dashboard";

type RecentAlertsProps = {
  data: AlertAnalytics;
  alerts: Alert[];
  loading: boolean;
  error: boolean;
};

const severityStyles: Record<string, string> = {
  CRITICAL: "bg-red-500/10 text-red-700 dark:text-red-400",
  HIGH: "bg-red-500/10 text-red-700 dark:text-red-400",
  MODERATE: "bg-amber-500/10 text-amber-700 dark:text-amber-400",
  MEDIUM: "bg-amber-500/10 text-amber-700 dark:text-amber-400",
  LOW: "bg-emerald-500/10 text-emerald-700 dark:text-emerald-400",
};

export default function RecentAlerts({ data, alerts, loading, error }: RecentAlertsProps) {
  const recent = [...alerts].sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()).slice(0, 2);
  const overview = [
    { label: "High", value: data.high_alerts, description: "Critical attention required", icon: AlertTriangle, color: "text-red-600" },
    { label: "Medium", value: data.medium_alerts, description: "Review recommended", icon: AlertCircle, color: "text-amber-600" },
    { label: "Low", value: data.low_alerts, description: "Low severity", icon: CheckCircle2, color: "text-emerald-600" },
  ];

  return <Card><CardHeader className="flex-row items-center justify-between"><div><CardTitle className="text-lg font-semibold">Alert overview</CardTitle><p className="mt-1 text-sm text-muted-foreground">{data.total_alerts} total alert{data.total_alerts === 1 ? "" : "s"}</p></div><Link to="/alerts" className="inline-flex items-center gap-1 text-sm font-medium text-primary hover:text-primary/80">View all <ArrowRight className="size-4" /></Link></CardHeader><CardContent className="space-y-5"><div className="space-y-3">{overview.map(({ label, value, description, icon: Icon, color }) => <div key={label} className="flex items-center justify-between rounded-xl px-2 py-2 transition hover:bg-muted/50"><div className="flex items-center gap-3"><span className={`flex size-9 items-center justify-center rounded-xl bg-muted ${color}`}><Icon className="size-4" /></span><div><p className="font-semibold text-foreground">{label} alerts</p><p className="text-sm text-muted-foreground">{description}</p></div></div><span className="text-lg font-semibold tabular-nums text-foreground">{value}</span></div>)}</div>
    <div className="border-t border-border pt-4"><p className="mb-3 text-xs font-semibold uppercase tracking-wide text-muted-foreground">Recent activity</p>{loading && <div className="flex items-center gap-2 py-2 text-sm text-muted-foreground"><RefreshCw className="size-4 animate-spin" /> Loading alerts…</div>}{!loading && error && <p className="py-2 text-sm text-muted-foreground">Recent alert details are unavailable.</p>}{!loading && !error && recent.length === 0 && <div className="flex items-center gap-2 rounded-lg bg-emerald-500/10 px-3 py-3 text-sm text-emerald-700 dark:text-emerald-400"><CheckCircle2 className="size-4 shrink-0" /> No recent alerts.</div>}{!loading && !error && recent.map((alert) => <Link key={alert.id} to="/alerts" className="mb-2 block rounded-lg p-2 transition hover:bg-muted"><div className="flex items-center justify-between gap-2"><p className="truncate text-sm font-medium text-foreground">{alert.message}</p><span className={`shrink-0 rounded-full px-2 py-0.5 text-xs font-semibold ${severityStyles[alert.severity.toUpperCase()] ?? "bg-muted text-muted-foreground"}`}>{alert.severity}</span></div><p className="mt-1 text-xs text-muted-foreground">Batch #{alert.batch_id}</p></Link>)}</div>
  </CardContent></Card>;
}
