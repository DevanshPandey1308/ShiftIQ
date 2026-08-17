import { Check, Monitor, Moon, Palette, Sun } from "lucide-react";
import { useTheme } from "next-themes";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const options = [
  { value: "light", title: "Light", description: "Use ShiftIQ's light workspace theme.", icon: Sun },
  { value: "dark", title: "Dark", description: "Use a darker theme for low-light environments.", icon: Moon },
  { value: "system", title: "System", description: "Match your device's current appearance.", icon: Monitor },
] as const;

export default function Settings() {
  const { theme, setTheme } = useTheme();
  return <div className="mx-auto max-w-4xl space-y-6"><div><p className="text-sm font-medium text-primary">PREFERENCES</p><h1 className="mt-1 text-3xl font-semibold tracking-tight text-foreground">Settings</h1><p className="mt-2 text-sm text-muted-foreground">Control the appearance of your ShiftIQ workspace.</p></div><Card><CardHeader><div className="flex items-center gap-3"><div className="flex size-10 items-center justify-center rounded-xl bg-primary/10 text-primary"><Palette className="size-5" /></div><div><CardTitle>Theme preference</CardTitle><p className="mt-1 text-sm text-muted-foreground">Your choice is saved on this device.</p></div></div></CardHeader><CardContent className="grid gap-3 md:grid-cols-3">{options.map(({ value, title, description, icon: Icon }) => { const selected = theme === value; return <button key={value} type="button" onClick={() => setTheme(value)} className={`relative flex min-h-36 flex-col rounded-xl border p-5 text-left transition ${selected ? "border-primary bg-primary/5 ring-2 ring-primary/20" : "border-border bg-card hover:bg-muted/60"}`}><Icon className={`size-5 ${selected ? "text-primary" : "text-muted-foreground"}`} /><p className="mt-4 font-semibold text-foreground">{title}</p><p className="mt-1 text-sm leading-5 text-muted-foreground">{description}</p>{selected && <span className="absolute right-4 top-4 flex size-5 items-center justify-center rounded-full bg-primary text-primary-foreground"><Check className="size-3" /></span>}</button>; })}</CardContent></Card><p className="rounded-xl border border-border bg-muted/35 px-4 py-3 text-sm text-muted-foreground">Additional account preferences are intentionally unavailable until they are supported by the existing API.</p></div>;
}
