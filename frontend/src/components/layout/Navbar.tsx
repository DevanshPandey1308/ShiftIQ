import { Bell, ChevronDown, LogOut, Menu, Moon, Settings, Sun, User } from "lucide-react";
import { useTheme } from "next-themes";
import { useLocation, useNavigate } from "react-router-dom";

import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuLabel, DropdownMenuSeparator, DropdownMenuTrigger } from "@/components/ui/dropdown-menu";
import { authService } from "@/services/authService";
import { getInitials, getSessionUser } from "@/lib/session";

const pageNames: Record<string, string> = { "/dashboard": "Dashboard", "/models": "Models", "/datasets": "Datasets", "/batches": "Batches", "/reports": "Drift Reports", "/alerts": "Alerts", "/webhooks": "Webhooks", "/profile": "Profile", "/settings": "Settings" };

export default function Navbar({ onMenuClick }: { onMenuClick: () => void }) {
  const { resolvedTheme, setTheme } = useTheme();
  const location = useLocation();
  const navigate = useNavigate();
  const user = getSessionUser();
  const initials = getInitials(user.name);
  const logout = () => { authService.logout(); navigate("/login", { replace: true }); };

  return <header className="sticky top-0 z-20 flex h-20 items-center justify-between border-b border-border bg-background/85 px-4 backdrop-blur-xl sm:px-6 lg:px-8"><div className="flex items-center gap-3"><Button aria-label="Open navigation" variant="ghost" size="icon" className="lg:hidden" onClick={onMenuClick}><Menu /></Button><div><p className="text-xs font-medium text-muted-foreground">Workspace</p><h1 className="text-lg font-semibold tracking-tight">{pageNames[location.pathname] ?? "ShiftIQ"}</h1></div></div><div className="flex items-center gap-2"><Button aria-label="Open alerts" title="Alerts" variant="ghost" size="icon" onClick={() => navigate("/alerts")}><Bell /></Button><Button aria-label="Toggle theme" variant="ghost" size="icon" onClick={() => setTheme(resolvedTheme === "dark" ? "light" : "dark")}>{resolvedTheme === "dark" ? <Sun /> : <Moon />}</Button><DropdownMenu><DropdownMenuTrigger render={<Button aria-label="Open account menu" variant="ghost" className="h-10 gap-2 px-2" />}><Avatar className="size-8"><AvatarFallback>{initials}</AvatarFallback></Avatar><span className="hidden max-w-32 truncate text-sm sm:inline">{user.name}</span><ChevronDown className="hidden size-3.5 text-muted-foreground sm:block" /></DropdownMenuTrigger><DropdownMenuContent align="end" className="z-50 w-60 p-1.5"><DropdownMenuLabel className="px-2 py-2"><div className="flex items-center gap-3"><Avatar className="size-9"><AvatarFallback>{initials}</AvatarFallback></Avatar><div className="min-w-0"><p className="truncate font-medium text-foreground">{user.name}</p><p className="text-xs font-normal text-emerald-600 dark:text-emerald-400">Authenticated</p></div></div></DropdownMenuLabel><DropdownMenuSeparator /><DropdownMenuItem onClick={() => navigate("/profile")}><User /> Profile</DropdownMenuItem><DropdownMenuItem onClick={() => navigate("/settings")}><Settings /> Settings</DropdownMenuItem><DropdownMenuSeparator /><DropdownMenuItem variant="destructive" onClick={logout}><LogOut /> Log out</DropdownMenuItem></DropdownMenuContent></DropdownMenu></div></header>;
}
