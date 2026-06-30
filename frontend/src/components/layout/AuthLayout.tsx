import type { ReactNode } from "react";

interface AuthLayoutProps {
  children: ReactNode;
}

/**
 * Signature element: a faux "judge verdict" panel rendered in mono type,
 * cycling through the kind of states a CP judge actually shows. It's the one
 * piece of personality on an otherwise quiet, disciplined auth screen.
 */
export function AuthLayout({ children }: AuthLayoutProps) {
  return (
    <div className="min-h-screen w-full bg-(--color-bg) flex">
      {/* Left: brand panel, hidden on small screens */}
      <div className="hidden lg:flex lg:w-1/2 flex-col justify-between p-12 border-r border-(--color-border) relative overflow-hidden">
        <div className="absolute inset-0 opacity-[0.03] pointer-events-none">
          <div
            className="w-full h-full"
            style={{
              backgroundImage:
                "linear-gradient(var(--color-text-primary) 1px, transparent 1px), linear-gradient(90deg, var(--color-text-primary) 1px, transparent 1px)",
              backgroundSize: "40px 40px",
            }}
          />
        </div>

        <div className="relative z-10">
          <div className="flex items-center gap-2.5">
            <div className="h-8 w-8 rounded-md bg-(--color-accent) flex items-center justify-center font-mono font-bold text-black text-sm">
              {"</>"}
            </div>
            <span className="font-semibold text-lg tracking-tight">CP Nexus</span>
          </div>
          <p className="mt-2 text-(--color-text-secondary) text-sm">
            One Dashboard. Every Platform. Every Contest.
          </p>
        </div>

        <div className="relative z-10 font-mono text-sm space-y-2">
          <JudgeLine verdict="AC" label="Two Sum" detail="0.04s · 7.2MB" />
          <JudgeLine verdict="AC" label="Container With Most Water" detail="0.06s · 9.1MB" />
          <JudgeLine verdict="WA" label="Sliding Window Max" detail="test 14" />
          <JudgeLine verdict="SYNC" label="codeforces · tourist" detail="rating 3800" />
        </div>

        <div className="relative z-10 text-(--color-text-muted) text-xs">
          Codeforces · LeetCode · CodeChef · GeeksforGeeks
        </div>
      </div>

      {/* Right: form panel */}
      <div className="flex-1 flex items-center justify-center p-6 sm:p-12">
        <div className="w-full max-w-sm">{children}</div>
      </div>
    </div>
  );
}

function JudgeLine({
  verdict,
  label,
  detail,
}: {
  verdict: "AC" | "WA" | "SYNC";
  label: string;
  detail: string;
}) {
  const verdictColor =
    verdict === "AC"
      ? "text-(--color-accent)"
      : verdict === "WA"
        ? "text-(--color-danger)"
        : "text-(--color-text-secondary)";

  return (
    <div className="flex items-center gap-3 text-(--color-text-secondary)">
      <span className={`w-12 shrink-0 font-semibold ${verdictColor}`}>{verdict}</span>
      <span className="text-(--color-text-primary) truncate">{label}</span>
      <span className="ml-auto text-(--color-text-muted) text-xs shrink-0">{detail}</span>
    </div>
  );
}
