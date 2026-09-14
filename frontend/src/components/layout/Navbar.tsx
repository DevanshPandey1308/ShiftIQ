import { Bell, Menu, Moon, Sun } from "lucide-react";
import { useTheme } from "next-themes";
import { useLocation, useNavigate } from "react-router-dom";

import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import { getInitials, getSessionUser } from "@/lib/session";

const pageNames: Record<string, string> = { "/dashboard": "Dashboard", "/models": "Models", "/datasets": "Datasets", "/batches": "Batches", "/reports": "Drift Reports", "/alerts": "Alerts", "/webhooks": "Webhooks", "/profile": "Profile", "/settings": "Settings" };

export default function Navbar({ onMenuClick }: { onMenuClick: () => void }) {
  const { resolvedTheme, setTheme } = useTheme();
  const location = useLocation();
  const navigate = useNavigate();
  const user = getSessionUser();
  const initials = getInitials(user.name);

  return <header className="sticky top-0 z-20 flex h-20 items-center justify-between border-b border-slate-200/80 bg-[var(--background)] px-4 backdrop-blur-xl dark:border-slate-800 sm:px-6 lg:px-8"><div className="flex items-center gap-3"><Button aria-label="Open navigation" variant="ghost" size="icon" className="lg:hidden" onClick={onMenuClick}><Menu /></Button><div><p className="text-xs font-medium text-muted-foreground">Workspace</p><h1 className="text-xl font-semibold tracking-tight">{pageNames[location.pathname] ?? "ShiftIQ"}</h1></div></div><div className="flex items-center gap-2"><Button aria-label="Open alerts" title="Alerts" variant="ghost" size="icon" onClick={() => navigate("/alerts")}><Bell /></Button><button type="button" aria-label="Toggle theme" title="Toggle theme" className="relative flex h-9 w-[4.5rem] items-center rounded-full border border-border bg-muted p-1 transition-colors" onClick={() => setTheme(resolvedTheme === "dark" ? "light" : "dark")}><Sun className="absolute left-2 size-4 text-amber-500" /><Moon className="absolute right-2 size-4 text-slate-500 dark:text-slate-300" /><span className={`relative size-7 rounded-full bg-[var(--card)] shadow-sm transition-transform duration-200 ${resolvedTheme === "dark" ? "translate-x-9" : "translate-x-0"}`} /></button><Button aria-label="Open profile" variant="ghost" className="h-10 gap-2 px-2" onClick={() => navigate("/profile")}><Avatar className="size-8"><AvatarFallback>{initials}</AvatarFallback></Avatar><span className="hidden max-w-32 truncate text-sm sm:inline">{user.name}</span></Button></div></header>;
}
