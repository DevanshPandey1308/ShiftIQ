import { NavLink } from "react-router-dom";
import type { LucideIcon } from "lucide-react";
type SidebarItemProps = {
  title: string;
  icon: LucideIcon;
  href: string;
};

export default function SidebarItem({
  title,
  icon: Icon,
  href,
}: SidebarItemProps) {
  return (
    <NavLink
      to={href}
      className={({ isActive }) =>
        `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-all duration-200 ${
          isActive
            ? "bg-blue-50 text-blue-600"
            : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
        }`
      }
    >
      <Icon className="h-5 w-5" />

      <span>{title}</span>
    </NavLink>
  );
}