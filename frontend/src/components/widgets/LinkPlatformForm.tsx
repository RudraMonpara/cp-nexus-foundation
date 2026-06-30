import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useLinkPlatform } from "@/hooks/usePlatforms";
import type { Platform } from "@/types/api";

const SUPPORTED_PLATFORMS: { value: Platform; label: string; available: boolean }[] = [
  { value: "codeforces", label: "Codeforces", available: true },
  { value: "leetcode", label: "LeetCode", available: false },
  { value: "codechef", label: "CodeChef", available: false },
  { value: "geeksforgeeks", label: "GeeksforGeeks", available: false },
];

export function LinkPlatformForm() {
  const [platform, setPlatform] = useState<Platform>("codeforces");
  const [handle, setHandle] = useState("");
  const linkPlatform = useLinkPlatform();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!handle.trim()) return;
    linkPlatform.mutate(
      { platform, handle: handle.trim() },
      { onSuccess: () => setHandle("") }
    );
  };

  return (
    <form onSubmit={handleSubmit} className="flex flex-col sm:flex-row gap-3">
      <select
        value={platform}
        onChange={(e) => setPlatform(e.target.value as Platform)}
        className="h-10 rounded-lg border border-(--color-border) bg-(--color-surface) px-3 text-sm text-(--color-text-primary)"
      >
        {SUPPORTED_PLATFORMS.map((p) => (
          <option key={p.value} value={p.value} disabled={!p.available}>
            {p.label}
            {!p.available ? " (coming soon)" : ""}
          </option>
        ))}
      </select>

      <Input
        placeholder="Your handle on this platform"
        value={handle}
        onChange={(e) => setHandle(e.target.value)}
        className="flex-1"
      />

      <Button type="submit" disabled={linkPlatform.isPending || !handle.trim()}>
        {linkPlatform.isPending ? "Linking…" : "Link handle"}
      </Button>
    </form>
  );
}
