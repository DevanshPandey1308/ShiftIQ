import { useEffect, useState } from "react";
import { BadgeCheck, Bell, BrainCircuit, Database, FileBarChart2, LayoutDashboard, Mail, Palette, Settings, ShieldCheck, UserRound } from "lucide-react";
import { Link } from "react-router-dom";
import { useTheme } from "next-themes";

import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { dashboardService } from "@/services/dashboardService";
import { driftReportService } from "@/services/driftReportService";
import { getInitials, getSessionUser } from "@/lib/session";
import type { DashboardSummary } from "@/types/dashboard";

const links = [
  { label: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
  { label: "Models", href: "/models", icon: BrainCircuit },
  { label: "Datasets", href: "/datasets", icon: Database },
  { label: "Drift reports", href: "/reports", icon: FileBarChart2 },
  { label: "Settings", href: "/settings", icon: Settings },
];

export default function Profile() {
  const user = getSessionUser();
  const { theme, resolvedTheme } = useTheme();
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [reportCount, setReportCount] = useState<number | null>(null);
  const appearance = theme === "system" ? `System (${resolvedTheme ?? "default"})` : theme ?? "System";

  useEffect(() => {
    let active = true;
    void Promise.all([dashboardService.getSummary(), driftReportService.getAll()]).then(([summaryData, reports]) => {
      if (!active) return;
      setSummary(summaryData);
      setReportCount(reports.length);
    }).catch((error) => console.error("Failed to load workspace overview:", error));
    return () => { active = false; };
  }, []);

  const metrics = [
    { label: "Models monitored", value: summary?.total_models, href: "/models", icon: BrainCircuit },
    { label: "Datasets", value: summary?.total_datasets, href: "/datasets", icon: Database },
    { label: "Drift reports", value: reportCount, href: "/reports", icon: FileBarChart2 },
    { label: "Open alerts", value: summary?.active_alerts, href: "/alerts", icon: Bell },
  ];

  return <div className="mx-auto max-w-5xl space-y-6"><div><p className="text-sm font-medium text-primary">ACCOUNT</p><h1 className="mt-1 text-3xl font-semibold tracking-tight text-foreground">Your profile</h1><p className="mt-2 text-sm text-muted-foreground">Account details and a live view of your ShiftIQ workspace.</p></div><Card className="overflow-hidden"><div className="h-28 bg-gradient-to-r from-indigo-600 via-violet-600 to-sky-500" /><CardContent className="relative px-6 pb-7 sm:px-8"><Avatar className="-mt-12 size-24 border-4 border-card text-xl shadow-lg"><AvatarFallback>{getInitials(user.name)}</AvatarFallback></Avatar><div className="mt-4 flex flex-col gap-1 sm:flex-row sm:items-center sm:justify-between"><div><h2 className="text-2xl font-semibold text-foreground">{user.name}</h2><p className="mt-1 text-sm text-muted-foreground">ShiftIQ workspace member</p></div><span className="mt-3 inline-flex w-fit items-center gap-1.5 rounded-full bg-emerald-500/10 px-3 py-1.5 text-sm font-medium text-emerald-700 dark:text-emerald-400 sm:mt-0"><BadgeCheck className="size-4" /> Authenticated</span></div></CardContent></Card><Card><CardHeader><CardTitle>Account details</CardTitle></CardHeader><CardContent className="grid gap-4 sm:grid-cols-2"><div className="flex items-start gap-3 rounded-xl border border-border bg-muted/35 p-4"><UserRound className="mt-0.5 size-5 text-primary" /><div><p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">Account name</p><p className="mt-1 font-medium text-foreground">{user.name}</p></div></div><div className="flex items-start gap-3 rounded-xl border border-border bg-muted/35 p-4"><Mail className="mt-0.5 size-5 text-primary" /><div><p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">Email</p><p className="mt-1 break-all font-medium text-foreground">{user.email ?? "Not included in this session"}</p></div></div><div className="flex items-start gap-3 rounded-xl border border-border bg-muted/35 p-4 sm:col-span-2"><Palette className="mt-0.5 size-5 text-primary" /><div><p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">Current appearance</p><p className="mt-1 font-medium capitalize text-foreground">{appearance}</p><p className="mt-1 text-sm text-muted-foreground">Saved locally on this device.</p></div></div></CardContent></Card><Card><CardHeader><CardTitle>ShiftIQ workspace overview</CardTitle></CardHeader><CardContent className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">{metrics.map(({ label, value, href, icon: Icon }) => <Link key={label} to={href} className="group rounded-xl border border-border bg-muted/25 p-4 transition hover:border-primary/30 hover:bg-primary/5"><Icon className="size-5 text-primary" /><p className="mt-4 text-2xl font-semibold tracking-tight text-foreground">{value ?? "—"}</p><p className="mt-1 text-sm text-muted-foreground group-hover:text-foreground">{label}</p></Link>)}</CardContent></Card><Card><CardHeader><CardTitle>Quick links</CardTitle></CardHeader><CardContent className="flex flex-wrap gap-3">{links.map(({ label, href, icon: Icon }) => <Button key={href} render={<Link to={href} />} variant="outline"><Icon /> {label}</Button>)}</CardContent></Card><div className="flex items-start gap-3 rounded-xl border border-border bg-muted/35 p-4 text-sm text-muted-foreground"><ShieldCheck className="mt-0.5 size-5 shrink-0 text-emerald-600" /><p>Profile information is shown only when it is included in your authenticated session. ShiftIQ does not create or edit account details from this page.</p></div></div>;
}
