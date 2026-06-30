"""
LeetCode adapter. LeetCode has no official public API — this uses the same
unofficial GraphQL endpoint (leetcode.com/graphql) that leetcode.com's own
frontend calls, which is the community-standard approach (used by tools like
leetcode-query, alfa-leetcode-api, etc). No auth/session cookie is needed for
public profile data — only LEETCODE_SESSION-gated queries (private profile
info, submission code) would require one, and we don't need those here.

Queries used:
  - matchedUser(username:)              -> profile existence + solved counts by difficulty
  - userContestRanking(username:)        -> current contest rating, ranking
  - userContestRankingHistory(username:) -> contest-by-contest rating history
  - recentAcSubmissionList(username:)    -> recent accepted submissions

Because everything is fetched through a single GraphQL endpoint, all of this
data is gathered in one combined query per fetch_stats() call instead of N
separate HTTP round-trips, which keeps this adapter lighter on LeetCode's
servers than a naive multi-request implementation.
"""
from datetime import datetime, timezone
from typing import List, Optional

import requests

from app.adapters.base_adapter import (
    BasePlatformAdapter,
    AdapterError,
    NormalizedStats,
)
from app.constants import Platform

LEETCODE_GRAPHQL_URL = "https://leetcode.com/graphql/"
REQUEST_TIMEOUT_SECONDS = 10

# LeetCode requires a browser-like User-Agent and a Referer matching its own
# origin, or it will reject the request with a non-JSON/HTML response.
REQUEST_HEADERS = {
    "Content-Type": "application/json",
    "Referer": "https://leetcode.com",
    "User-Agent": (
        "Mozilla/5.0 (compatible; CPNexusBot/1.0; "
        "+https://github.com/RudraMonpara/codearena-dashboard)"
    ),
}

COMBINED_PROFILE_QUERY = """
query getUserProfile($username: String!) {
  matchedUser(username: $username) {
    username
    profile {
      ranking
    }
    submitStats: submitStatsGlobal {
      acSubmissionNum {
        difficulty
        count
      }
    }
  }
  userContestRanking(username: $username) {
    attendedContestsCount
    rating
    globalRanking
    topPercentage
  }
  userContestRankingHistory(username: $username) {
    attended
    rating
    ranking
    trendDirection
    contest {
      title
      startTime
    }
  }
  recentAcSubmissionList(username: $username, limit: 20) {
    title
    titleSlug
    timestamp
  }
}
"""


class LeetCodeAdapter(BasePlatformAdapter):
    platform_name = Platform.LEETCODE

    def verify_handle_exists(self, handle: str) -> bool:
        try:
            result = self._query(COMBINED_PROFILE_QUERY, {"username": handle})
        except AdapterError:
            return False
        return result.get("matchedUser") is not None

    def fetch_stats(self, handle: str) -> NormalizedStats:
        result = self._query(COMBINED_PROFILE_QUERY, {"username": handle})

        matched_user = result.get("matchedUser")
        if matched_user is None:
            raise AdapterError(
                f"No LeetCode user found for handle '{handle}'", handle_not_found=True
            )

        solved = self._extract_solved_count(matched_user)
        contest_ranking = result.get("userContestRanking") or {}
        contest_history = self._normalize_contest_history(
            result.get("userContestRankingHistory") or []
        )
        recent_submissions = self._normalize_recent_submissions(
            result.get("recentAcSubmissionList") or []
        )

        rating = contest_ranking.get("rating")
        max_rating = self._derive_max_rating(contest_history, rating)

        return {
            "platform": self.platform_name,
            "username": handle,
            "rating": round(rating) if rating is not None else None,
            "max_rating": max_rating,
            "rank": self._format_rank(contest_ranking),
            "solved": solved,
            "contests": contest_history,
            "recentSubmissions": recent_submissions,
            "heatmap": [],  # submission calendar requires a separate, heavier query; deferred
            "ratingHistory": contest_history,
        }

    # -- internal helpers -------------------------------------------------

    def _query(self, query: str, variables: dict) -> dict:
        try:
            response = requests.post(
                LEETCODE_GRAPHQL_URL,
                json={"query": query, "variables": variables},
                headers=REQUEST_HEADERS,
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
        except requests.RequestException as exc:
            raise AdapterError(f"Network error calling LeetCode GraphQL: {exc}") from exc

        if response.status_code != 200:
            raise AdapterError(
                f"LeetCode GraphQL returned HTTP {response.status_code}"
            )

        try:
            payload = response.json()
        except ValueError as exc:
            raise AdapterError("LeetCode GraphQL returned non-JSON response") from exc

        if "errors" in payload and payload["errors"]:
            messages = "; ".join(e.get("message", "unknown error") for e in payload["errors"])
            raise AdapterError(f"LeetCode GraphQL error: {messages}")

        return payload.get("data", {})

    @staticmethod
    def _extract_solved_count(matched_user: dict) -> int:
        submit_stats = matched_user.get("submitStats") or {}
        ac_submission_num = submit_stats.get("acSubmissionNum") or []
        for entry in ac_submission_num:
            if entry.get("difficulty") == "All":
                return entry.get("count", 0)
        return 0

    @staticmethod
    def _format_rank(contest_ranking: dict) -> Optional[str]:
        global_ranking = contest_ranking.get("globalRanking")
        if global_ranking is None:
            return None
        return f"#{global_ranking:,}"

    def _normalize_contest_history(self, history: List[dict]) -> List[dict]:
        """
        LeetCode reports rating AFTER each contest (no separate before/after
        like Codeforces), so rating_before is derived as the previous
        attended contest's rating_after, keeping the schema consistent with
        the Codeforces adapter for the frontend's rating-history chart.
        """
        normalized = []
        previous_rating = None

        # API returns oldest-first already, but we don't rely on that —
        # sort explicitly by contest start time to be safe.
        attended = [
            entry for entry in history if entry.get("attended") and entry.get("contest")
        ]
        attended.sort(key=lambda e: e["contest"].get("startTime", 0))

        for entry in attended:
            contest = entry.get("contest", {})
            rating_after = entry.get("rating")
            start_time = contest.get("startTime")

            normalized.append(
                {
                    "name": contest.get("title", "Unknown Contest"),
                    "rating_before": round(previous_rating) if previous_rating is not None else None,
                    "rating_after": round(rating_after) if rating_after is not None else None,
                    "rank": entry.get("ranking"),
                    "contest_date": (
                        datetime.fromtimestamp(start_time, tz=timezone.utc).isoformat()
                        if start_time
                        else None
                    ),
                }
            )
            if rating_after is not None:
                previous_rating = rating_after

        return normalized

    @staticmethod
    def _normalize_recent_submissions(submissions: List[dict]) -> List[dict]:
        normalized = []
        for entry in submissions:
            title_slug = entry.get("titleSlug")
            timestamp = entry.get("timestamp")
            normalized.append(
                {
                    "problem_name": entry.get("title", "Unknown"),
                    # recentAcSubmissionList only returns accepted submissions —
                    # LeetCode's GraphQL has no equivalent "all submissions with
                    # verdict" query without an authenticated session.
                    "verdict": "AC",
                    "language": None,
                    "submitted_at": (
                        datetime.fromtimestamp(int(timestamp), tz=timezone.utc).isoformat()
                        if timestamp
                        else None
                    ),
                    "problem_url": (
                        f"https://leetcode.com/problems/{title_slug}/"
                        if title_slug
                        else None
                    ),
                }
            )
        return normalized

    @staticmethod
    def _derive_max_rating(contest_history: List[dict], current_rating: Optional[float]) -> Optional[int]:
        ratings = [
            entry["rating_after"]
            for entry in contest_history
            if entry.get("rating_after") is not None
        ]
        if current_rating is not None:
            ratings.append(round(current_rating))
        return max(ratings) if ratings else None
