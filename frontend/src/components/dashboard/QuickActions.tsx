import { ArrowRight, Database, FileBarChart2, Package, PlusCircle } from "lucide-react";
import { Link } from "react-router-dom";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const actions = [
  { title: "Register model", description: "Add a model to monitor.", href: "/models", icon: PlusCircle },
  { title: "Add dataset", description: "Upload a baseline dataset.", href: "/datasets", icon: Database },
  { title: "Upload batch", description: "Run a new drift check.", href: "/batches", icon: Package },
  { title: "View reports", description: "Review drift findings.", href: "/reports", icon: FileBarChart2 },
];

export default function QuickActions() {
  return <Card><CardHeader><CardTitle>Quick actions</CardTitle><p className="text-sm text-muted-foreground">Move common monitoring work forward.</p></CardHeader><CardContent className="grid gap-3 sm:grid-cols-2">{actions.map(({ title, description, href, icon: Icon }) => <Link key={href} to={href} className="group flex items-center gap-3 rounded-xl border border-border bg-muted/25 p-4 transition hover:border-primary/30 hover:bg-primary/5 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"><span className="flex size-10 shrink-0 items-center justify-center rounded-lg bg-primary/10 text-primary"><Icon className="size-5" /></span><span className="min-w-0 flex-1"><span className="block font-medium text-foreground">{title}</span><span className="mt-0.5 block text-sm text-muted-foreground">{description}</span></span><ArrowRight className="size-4 shrink-0 text-muted-foreground transition group-hover:translate-x-0.5 group-hover:text-primary" /></Link>)}</CardContent></Card>;
}
