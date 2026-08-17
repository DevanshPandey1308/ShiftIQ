import {
  LayoutDashboard,
  BrainCircuit,
  Database,
  Package,
  Activity,
  Bell,
  Webhook,
  User,
  Settings,
} from "lucide-react";

import SidebarItem from "./SidebarItem";
import { ScrollArea } from "@/components/ui/scroll-area";

const navigation = [
  {
    title: "Overview",
    items: [
      {
        title: "Dashboard",
        href: "/",
        icon: LayoutDashboard,
      },
    ],
  },
  {
    title: "Monitoring",
    items: [
      {
        title: "Models",
        href: "/models",
        icon: BrainCircuit,
      },
      {
        title: "Datasets",
        href: "/datasets",
        icon: Database,
      },
      {
        title: "Batches",
        href: "/batches",
        icon: Package,
      },
      {
        title: "Drift Reports",
        href: "/reports",
        icon: Activity,
      },
    ],
  },
  {
    title: "Management",
    items: [
      {
        title: "Alerts",
        href: "/alerts",
        icon: Bell,
      },
      {
        title: "Webhooks",
        href: "/webhooks",
        icon: Webhook,
      },
    ],
  },
  {
    title: "Settings",
    items: [
      {
        title: "Profile",
        href: "/profile",
        icon: User,
      },
      {
        title: "Settings",
        href: "/settings",
        icon: Settings,
      },
    ],
  },
];

export default function Sidebar() {
  return (
    <aside className="h-screen w-64 border-r bg-white">

      <div className="border-b px-6 py-5">
        <h1 className="text-2xl font-bold tracking-tight text-blue-600">
          ShiftIQ
        </h1>
      </div>

      <ScrollArea className="h-[calc(100vh-80px)]">

        <div className="space-y-8 p-4">

          {navigation.map((section) => (
            <div key={section.title}>

              <h2 className="mb-2 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
                {section.title}
              </h2>

              <div className="space-y-1">

                {section.items.map((item) => (
                  <SidebarItem
                    key={item.title}
                    title={item.title}
                    href={item.href}
                    icon={item.icon}
                  />
                ))}

              </div>

            </div>
          ))}

        </div>

      </ScrollArea>

    </aside>
  );
}