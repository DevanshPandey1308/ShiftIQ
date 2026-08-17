import { NavLink } from "react-router-dom";
import type { LucideIcon } from "lucide-react";
type SidebarItemProps = {
  title: string;
  icon: LucideIcon;
  href: string;
  onNavigate?: () => void;
};

export default function SidebarItem({
  title,
  icon: Icon,
  href,
  onNavigate,
}: SidebarItemProps) {
  return (
    <NavLink
      to={href}
      end
      onClick={onNavigate}
      className={({ isActive }) =>
        `group relative flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-all duration-200 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring ${
          isActive
            ? "bg-primary/10 font-semibold text-primary shadow-sm shadow-primary/5 before:absolute before:inset-y-2 before:left-0 before:w-0.5 before:rounded-full before:bg-primary"
            : "text-muted-foreground hover:bg-muted/80 hover:text-foreground"
        }`
      }
    >
      {({ isActive }) => <><Icon className={`h-5 w-5 transition-colors ${isActive ? "text-primary" : "text-muted-foreground group-hover:text-foreground"}`} /><span>{title}</span></>}
    </NavLink>
  );
}
