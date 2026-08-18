import { ArrowRight, Database, FileBarChart2, Package, PlusCircle } from "lucide-react";
import { Link } from "react-router-dom";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const actions = [
  { title: "Register model", description: "Add a model to monitor.", href: "/models", icon: PlusCircle, tone: "bg-primary/10 text-primary" },
  { title: "Add dataset", description: "Upload a baseline dataset.", href: "/datasets", icon: Database, tone: "bg-sky-500/10 text-sky-600 dark:text-sky-400" },
  { title: "Upload batch", description: "Run a new drift check.", href: "/batches", icon: Package, tone: "bg-amber-500/10 text-amber-600 dark:text-amber-400" },
  { title: "View reports", description: "Review drift findings.", href: "/reports", icon: FileBarChart2, tone: "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400" },
];

export default function QuickActions() {
  return <Card><CardHeader><CardTitle className="text-lg font-semibold">Quick actions</CardTitle><p className="text-sm text-muted-foreground">Move common monitoring work forward.</p></CardHeader><CardContent className="grid gap-3 sm:grid-cols-2">{actions.map(({ title, description, href, icon: Icon, tone }) => <Link key={href} to={href} className="group flex items-center gap-3 rounded-xl border border-border bg-muted/20 p-4 transition-all duration-200 hover:-translate-y-0.5 hover:border-primary/25 hover:bg-primary/5 hover:shadow-sm focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"><span className={`flex size-11 shrink-0 items-center justify-center rounded-xl ${tone}`}><Icon className="size-5" /></span><span className="min-w-0 flex-1"><span className="block font-semibold text-foreground">{title}</span><span className="mt-0.5 block text-sm text-muted-foreground">{description}</span></span><ArrowRight className="size-4 shrink-0 text-muted-foreground transition group-hover:translate-x-0.5 group-hover:text-primary" /></Link>)}</CardContent></Card>;
}
