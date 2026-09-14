import type { LucideIcon } from "lucide-react";

import {
  Card,
  CardContent,
} from "@/components/ui/card";

interface MetricCardProps {
  title: string;
  value: string | number;
  description: string;
  icon: LucideIcon;
  tone?: "primary" | "blue" | "amber" | "red";
}

export default function MetricCard({
  title,
  value,
  description,
  icon: Icon,
  tone = "primary",
}: MetricCardProps) {
  const tones = {
    primary: "bg-primary/10 text-primary ring-primary/10",
    blue: "bg-sky-500/10 text-sky-600 ring-sky-500/10 dark:text-sky-400",
    amber: "bg-amber-500/10 text-amber-600 ring-amber-500/10 dark:text-amber-400",
    red: "bg-rose-500/10 text-rose-600 ring-rose-500/10 dark:text-rose-400",
  };
  return (
    <Card className="min-h-34 !ring-0 bg-[var(--card)] shadow-md shadow-slate-950/[0.06] transition-all duration-200 hover:-translate-y-0.5 hover:shadow-lg hover:shadow-slate-950/[0.09]">
      <CardContent className="flex h-full items-center gap-3.5 p-4 sm:p-5">
        <div className={`flex size-11 shrink-0 items-center justify-center rounded-xl ring-1 ${tones[tone]}`}>
          <Icon className="size-5" />
        </div>
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.08em] text-muted-foreground">
            {title}
          </p>

          <p className="mt-1 text-3xl font-bold tracking-tight text-foreground">
            {value}
          </p>

          <p className="mt-1 text-sm text-muted-foreground">
            {description}
          </p>
        </div>

      </CardContent>
    </Card>
  );
}
