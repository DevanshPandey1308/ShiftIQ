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
      onClick={onNavigate}
      className={({ isActive }) =>
        `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-all duration-200 ${
          isActive
            ? "bg-primary/10 text-primary"
            : "text-muted-foreground hover:bg-muted hover:text-foreground"
        }`
      }
    >
      <Icon className="h-5 w-5" />

      <span>{title}</span>
    </NavLink>
  );
}
