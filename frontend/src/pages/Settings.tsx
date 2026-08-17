import { Check, LogOut, Monitor, Moon, Palette, ShieldCheck, Sun, Webhook } from "lucide-react";
import { useTheme } from "next-themes";
import { Link, useNavigate } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { authService } from "@/services/authService";

const options = [
  { value: "light", title: "Light", description: "Use ShiftIQ's light workspace theme.", icon: Sun },
  { value: "dark", title: "Dark", description: "Use a darker theme for low-light environments.", icon: Moon },
  { value: "system", title: "System", description: "Match your device's current appearance.", icon: Monitor },
] as const;

export default function Settings() {
  const { theme, setTheme } = useTheme();
  const navigate = useNavigate();
  const logout = () => { authService.logout(); navigate("/login", { replace: true }); };

  return <div className="mx-auto max-w-4xl space-y-6"><div><p className="text-sm font-medium text-primary">PREFERENCES</p><h1 className="mt-1 text-3xl font-semibold tracking-tight text-foreground">Settings</h1><p className="mt-2 text-sm text-muted-foreground">Manage the controls available for your ShiftIQ workspace.</p></div><Card><CardHeader><div className="flex items-center gap-3"><div className="flex size-10 items-center justify-center rounded-xl bg-primary/10 text-primary"><Palette className="size-5" /></div><div><CardTitle>Appearance</CardTitle><p className="mt-1 text-sm text-muted-foreground">Your theme preference is saved locally on this device.</p></div></div></CardHeader><CardContent className="grid gap-3 md:grid-cols-3">{options.map(({ value, title, description, icon: Icon }) => { const selected = theme === value; return <button key={value} type="button" aria-pressed={selected} onClick={() => setTheme(value)} className={`relative flex min-h-36 flex-col rounded-xl border p-5 text-left transition ${selected ? "border-primary bg-primary/5 ring-2 ring-primary/20" : "border-border bg-card hover:bg-muted/60"}`}><Icon className={`size-5 ${selected ? "text-primary" : "text-muted-foreground"}`} /><p className="mt-4 font-semibold text-foreground">{title}</p><p className="mt-1 text-sm leading-5 text-muted-foreground">{description}</p>{selected && <span className="absolute right-4 top-4 flex size-5 items-center justify-center rounded-full bg-primary text-primary-foreground"><Check className="size-3" /></span>}</button>; })}</CardContent></Card><Card><CardHeader><CardTitle>Notifications</CardTitle></CardHeader><CardContent className="flex flex-col items-start justify-between gap-4 sm:flex-row sm:items-center"><p className="max-w-xl text-sm leading-6 text-muted-foreground">ShiftIQ notification delivery is managed through existing alerts and webhooks. Per-user notification preferences are not currently supported by the API.</p><Button render={<Link to="/webhooks" />} variant="outline"><Webhook /> Manage webhooks</Button></CardContent></Card><Card><CardHeader><CardTitle>Session</CardTitle></CardHeader><CardContent className="flex flex-col items-start justify-between gap-4 sm:flex-row sm:items-center"><div className="flex items-start gap-3"><ShieldCheck className="mt-0.5 size-5 text-emerald-600" /><p className="text-sm leading-6 text-muted-foreground">You are authenticated with the current ShiftIQ session. Password changes are not available in the existing product API.</p></div><Button variant="destructive" onClick={logout}><LogOut /> Log out</Button></CardContent></Card></div>;
}
