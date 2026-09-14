import { Activity, Bell, BrainCircuit, Database, LayoutDashboard, Package, Settings, ShieldCheck, User, Webhook, X } from "lucide-react";

import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import SidebarItem from "./SidebarItem";

const navigation = [
  { title: "Overview", items: [{ title: "Dashboard", href: "/dashboard", icon: LayoutDashboard }] },
  { title: "Monitoring", items: [{ title: "Models", href: "/models", icon: BrainCircuit }, { title: "Datasets", href: "/datasets", icon: Database }, { title: "Batches", href: "/batches", icon: Package }, { title: "Drift Reports", href: "/reports", icon: Activity }] },
  { title: "Management", items: [{ title: "Alerts", href: "/alerts", icon: Bell }, { title: "Webhooks", href: "/webhooks", icon: Webhook }] },
  { title: "Account", items: [{ title: "Profile", href: "/profile", icon: User }, { title: "Settings", href: "/settings", icon: Settings }] },
];

type SidebarProps = { mobileOpen: boolean; onNavigate: () => void };

export default function Sidebar({ mobileOpen, onNavigate }: SidebarProps) {
  return <>
    {mobileOpen && <button aria-label="Close navigation" onClick={onNavigate} className="fixed inset-0 z-30 bg-slate-950/35 backdrop-blur-sm lg:hidden" />}
    <aside className={`fixed inset-y-0 left-0 z-40 flex w-80 flex-col border-r border-slate-200/80 bg-[var(--card)] shadow-[5px_0_18px_-14px_rgba(15,23,42,0.28)] transition-transform duration-200 dark:border-slate-800 lg:translate-x-0 ${mobileOpen ? "translate-x-0" : "-translate-x-full"}`}>
      <div className="flex h-20 items-center justify-between border-b border-slate-200/80 px-6 dark:border-slate-800"><div className="flex items-center gap-3"><div className="flex size-10 items-center justify-center rounded-xl bg-primary text-primary-foreground shadow-lg shadow-primary/25"><Activity className="size-5" /></div><div><p className="text-lg font-semibold tracking-tight">ShiftIQ</p><p className="text-xs text-muted-foreground">Drift intelligence</p></div></div><Button variant="ghost" size="icon" className="lg:hidden" onClick={onNavigate}><X /></Button></div>
      <ScrollArea className="flex-1"><nav className="space-y-7 p-4">{navigation.map((section) => <div key={section.title}><p className="mb-2 px-3 text-[11px] font-semibold uppercase tracking-[0.14em] text-muted-foreground">{section.title}</p><div className="space-y-1">{section.items.map((item) => <SidebarItem key={item.title} {...item} onNavigate={onNavigate} />)}</div></div>)}</nav></ScrollArea>
      <div className="m-4 flex items-center gap-3 rounded-xl border border-border bg-muted/45 p-3 text-xs text-muted-foreground"><ShieldCheck className="size-4 text-emerald-500" /><span>Secure monitoring workspace</span></div>
    </aside>
  </>;
}
