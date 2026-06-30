export interface User {
  id: string;
  email: string;
  username: string;
  full_name: string | null;
  avatar_url: string | null;
  created_at: string | null;
}

export interface AuthResponse {
  user: User;
  access_token: string;
}

export type Platform = "codeforces" | "leetcode" | "codechef" | "geeksforgeeks";

export interface PlatformHandle {
  id: string;
  platform: Platform;
  handle: string;
  is_verified: boolean;
  created_at: string | null;
}

export type SyncStatus = "pending" | "syncing" | "success" | "failed";

export interface CachedStat {
  rating: number | null;
  max_rating: number | null;
  rank: string | null;
  solved_count: number;
  contest_count: number;
  extra_data: {
    recentSubmissions?: RecentSubmission[];
    heatmap?: unknown[];
  } | null;
  sync_status: SyncStatus;
  last_error: string | null;
  last_synced_at: string | null;
}

export interface RecentSubmission {
  problem_name: string;
  verdict: string;
  language: string | null;
  submitted_at: string | null;
  problem_url: string | null;
}

export interface ApiErrorBody {
  error: string;
  details?: Record<string, string[]>;
}
