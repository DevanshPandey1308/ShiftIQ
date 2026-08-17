import { Bell, Search } from "lucide-react";

import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";

export default function Navbar() {
  return (
    <header className="flex h-16 items-center justify-between border-b bg-white px-8">

      {/* Search */}

      <div className="relative w-96">

        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />

        <Input
          placeholder="Search..."
          className="pl-10"
        />

      </div>

      {/* Right Side */}

      <div className="flex items-center gap-4">

        <Button
          variant="ghost"
          size="icon"
        >
          <Bell className="h-5 w-5" />
        </Button>

        <Avatar>
          <AvatarFallback>
            DP
          </AvatarFallback>
        </Avatar>

      </div>

    </header>
  );
}