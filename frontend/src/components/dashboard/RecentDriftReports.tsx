import { ArrowRight, FileBarChart2, RefreshCw } from "lucide-react";
import { Link } from "react-router-dom";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { DriftReport } from "@/types/driftReport";

type RecentDriftReportsProps = {
  reports: DriftReport[];
  loading: boolean;
  error: boolean;
};

function formatDate(value: string) {
  return new Date(value).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

export default function RecentDriftReports({ reports, loading, error }: RecentDriftReportsProps) {
  const recentReports = [...reports]
    .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
    .slice(0, 5);

  return <Card><CardHeader className="flex-row items-center justify-between"><div><CardTitle className="text-lg font-semibold">Recent drift reports</CardTitle><p className="mt-1 text-sm text-muted-foreground">Latest completed drift analyses.</p></div><Link to="/reports" className="inline-flex items-center gap-1 text-sm font-semibold text-primary hover:text-primary/80">View all <ArrowRight className="size-4" /></Link></CardHeader><CardContent>
    {loading && <div className="flex min-h-44 items-center justify-center gap-2 text-sm text-muted-foreground"><RefreshCw className="size-4 animate-spin" /> Loading reports…</div>}
    {!loading && error && <div className="flex min-h-44 flex-col items-center justify-center text-center"><p className="text-sm text-muted-foreground">Recent reports could not be loaded.</p><Link to="/reports" className="mt-2 text-sm font-medium text-primary hover:underline">Open drift reports</Link></div>}
    {!loading && !error && recentReports.length === 0 && <div className="flex min-h-44 flex-col items-center justify-center text-center"><FileBarChart2 className="mb-3 size-8 text-muted-foreground" /><p className="font-medium text-foreground">No drift reports yet</p><p className="mt-1 max-w-sm text-sm text-muted-foreground">Completed batch analyses will appear here automatically.</p></div>}
    {!loading && !error && recentReports.length > 0 && <div className="divide-y divide-border">{recentReports.map((report) => <Link key={report.id} to="/reports" aria-label={`Open drift report for batch ${report.batch_id}`} className="group flex flex-col gap-3 rounded-xl py-4 first:pt-0 last:pb-0 transition sm:flex-row sm:items-center sm:justify-between hover:bg-muted/40 sm:-mx-3 sm:px-3"><div><p className="font-semibold text-foreground group-hover:text-primary">Batch #{report.batch_id}</p><p className="mt-1 text-sm text-muted-foreground">Generated {formatDate(report.created_at)}</p></div><div className="flex items-center gap-3"><span className="rounded-full bg-primary/10 px-2.5 py-1 text-xs font-semibold text-primary">Health {report.health_score.toFixed(1)}%</span><ArrowRight className="size-4 text-muted-foreground transition group-hover:translate-x-0.5 group-hover:text-primary" /></div></Link>)}</div>}
  </CardContent></Card>;
}
