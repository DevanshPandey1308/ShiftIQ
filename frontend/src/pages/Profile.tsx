import { BadgeCheck, LayoutDashboard, Mail, Palette, Settings, ShieldCheck, UserRound } from "lucide-react";
import { Link } from "react-router-dom";
import { useTheme } from "next-themes";

import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { getInitials, getSessionUser } from "@/lib/session";

export default function Profile() {
  const user = getSessionUser();
  const { theme, resolvedTheme } = useTheme();
  const appearance = theme === "system" ? `System (${resolvedTheme ?? "default"})` : theme ?? "System";

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div>
        <p className="text-sm font-medium text-primary">ACCOUNT</p>
        <h1 className="mt-1 text-3xl font-semibold tracking-tight text-foreground">Your profile</h1>
        <p className="mt-2 text-sm text-muted-foreground">Account details available from your current authenticated session.</p>
      </div>

      <Card className="overflow-hidden">
        <div className="h-28 bg-gradient-to-r from-indigo-600 via-violet-600 to-sky-500" />
        <CardContent className="relative px-6 pb-7 sm:px-8">
          <Avatar className="-mt-12 size-24 border-4 border-card text-xl shadow-lg"><AvatarFallback>{getInitials(user.name)}</AvatarFallback></Avatar>
          <div className="mt-4 flex flex-col gap-1 sm:flex-row sm:items-center sm:justify-between">
            <div><h2 className="text-2xl font-semibold text-foreground">{user.name}</h2><p className="mt-1 text-sm text-muted-foreground">ShiftIQ workspace member</p></div>
            <span className="mt-3 inline-flex w-fit items-center gap-1.5 rounded-full bg-emerald-500/10 px-3 py-1.5 text-sm font-medium text-emerald-700 dark:text-emerald-400 sm:mt-0"><BadgeCheck className="size-4" /> Authenticated</span>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>Account details</CardTitle></CardHeader>
        <CardContent className="grid gap-4 sm:grid-cols-2">
          <div className="flex items-start gap-3 rounded-xl border border-border bg-muted/35 p-4"><UserRound className="mt-0.5 size-5 text-primary" /><div><p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">Account name</p><p className="mt-1 font-medium text-foreground">{user.name}</p></div></div>
          <div className="flex items-start gap-3 rounded-xl border border-border bg-muted/35 p-4"><Mail className="mt-0.5 size-5 text-primary" /><div><p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">Email</p><p className="mt-1 break-all font-medium text-foreground">{user.email ?? "Not included in this session"}</p></div></div>
          <div className="flex items-start gap-3 rounded-xl border border-border bg-muted/35 p-4 sm:col-span-2"><Palette className="mt-0.5 size-5 text-primary" /><div><p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">Current appearance</p><p className="mt-1 font-medium capitalize text-foreground">{appearance}</p><p className="mt-1 text-sm text-muted-foreground">Saved locally on this device.</p></div></div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>Quick links</CardTitle></CardHeader>
        <CardContent className="flex flex-col gap-3 sm:flex-row">
          <Button render={<Link to="/settings" />} variant="outline" className="justify-start sm:justify-center"><Settings /> Appearance settings</Button>
          <Button render={<Link to="/dashboard" />} variant="outline" className="justify-start sm:justify-center"><LayoutDashboard /> Monitoring dashboard</Button>
        </CardContent>
      </Card>

      <div className="flex items-start gap-3 rounded-xl border border-border bg-muted/35 p-4 text-sm text-muted-foreground"><ShieldCheck className="mt-0.5 size-5 shrink-0 text-emerald-600" /><p>Profile information is shown only when it is included in your authenticated session. ShiftIQ does not create or edit account details from this page.</p></div>
    </div>
  );
}
