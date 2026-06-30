import { RefreshCw, Trash2 } from "lucide-react";

import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { usePlatformStats, useTriggerSync } from "@/hooks/useSync";
import { useUnlinkPlatform } from "@/hooks/usePlatforms";
import type { PlatformHandle } from "@/types/api";

const PLATFORM_LABELS: Record<string, string> = {
  codeforces: "Codeforces",
  leetcode: "LeetCode",
  codechef: "CodeChef",
  geeksforgeeks: "GeeksforGeeks",
};

function ratingColor(rating: number | null): string {
  if (rating === null) return "text-(--color-text-secondary)";
  if (rating < 1200) return "text-(--color-rating-newbie)";
  if (rating < 1400) return "text-(--color-rating-pupil)";
  if (rating < 1600) return "text-(--color-rating-specialist)";
  if (rating < 1900) return "text-(--color-rating-expert)";
  if (rating < 2100) return "text-(--color-rating-candidate-master)";
  if (rating < 2400) return "text-(--color-rating-master)";
  if (rating < 3000) return "text-(--color-rating-grandmaster)";
  return "text-(--color-rating-legendary)";
}

export function PlatformCard({ handle }: { handle: PlatformHandle }) {
  const { data: stats, isLoading } = usePlatformStats(handle.platform, true);
  const triggerSync = useTriggerSync(handle.platform);
  const unlink = useUnlinkPlatform();

  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <div>
          <p className="text-xs uppercase tracking-wide text-(--color-text-muted)">
            {PLATFORM_LABELS[handle.platform] ?? handle.platform}
          </p>
          <p className="font-mono text-sm mt-0.5">{handle.handle}</p>
        </div>
        <div className="flex items-center gap-1">
          <Button
            variant="ghost"
            size="icon"
            aria-label="Sync now"
            onClick={() => triggerSync.mutate()}
            disabled={triggerSync.isPending}
          >
            <RefreshCw
              className={triggerSync.isPending ? "animate-spin" : ""}
              size={16}
            />
          </Button>
          <Button
            variant="ghost"
            size="icon"
            aria-label="Remove handle"
            onClick={() => unlink.mutate(handle.platform)}
            disabled={unlink.isPending}
          >
            <Trash2 size={16} />
          </Button>
        </div>
      </CardHeader>

      <CardContent>
        {isLoading ? (
          <div className="h-16 animate-pulse rounded-md bg-(--color-surface-raised)" />
        ) : stats?.sync_status === "failed" ? (
          <p className="text-sm text-(--color-danger)">
            {stats.last_error ?? "Sync failed. Try syncing again."}
          </p>
        ) : (
          <div className="grid grid-cols-3 gap-4 font-mono">
            <Stat label="Rating" value={stats?.rating ?? "—"} valueClassName={ratingColor(stats?.rating ?? null)} />
            <Stat label="Max" value={stats?.max_rating ?? "—"} />
            <Stat label="Solved" value={stats?.solved_count ?? 0} />
          </div>
        )}
      </CardContent>
    </Card>
  );
}

function Stat({
  label,
  value,
  valueClassName,
}: {
  label: string;
  value: string | number;
  valueClassName?: string;
}) {
  return (
    <div>
      <p className="text-[11px] text-(--color-text-muted) uppercase tracking-wide">{label}</p>
      <p className={`text-lg font-semibold ${valueClassName ?? "text-(--color-text-primary)"}`}>
        {value}
      </p>
    </div>
  );
}
