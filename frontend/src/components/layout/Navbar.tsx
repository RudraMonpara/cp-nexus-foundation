import { LogOut } from "lucide-react";

import { Button } from "@/components/ui/button";
import { useAuth } from "@/contexts/AuthContext";

export function Navbar() {
  const { user, logout } = useAuth();

  return (
    <header className="h-16 border-b border-(--color-border) flex items-center justify-between px-6">
      <div className="flex items-center gap-2.5">
        <div className="h-7 w-7 rounded-md bg-(--color-accent) flex items-center justify-center font-mono font-bold text-black text-xs">
          {"</>"}
        </div>
        <span className="font-semibold tracking-tight">CP Nexus</span>
      </div>

      <div className="flex items-center gap-4">
        <span className="text-sm text-(--color-text-secondary) font-mono">
          {user?.username}
        </span>
        <Button variant="ghost" size="icon" aria-label="Sign out" onClick={logout}>
          <LogOut size={16} />
        </Button>
      </div>
    </header>
  );
}
