"""
Codeforces adapter. Codeforces has a clean, official, rate-limited (1 req/2s
per the docs) public JSON API, so this is the simplest adapter — no scraping.

Endpoints used:
  - user.info?handles={handle}      -> current rating, max rating, rank
  - user.rating?handle={handle}     -> full contest-by-contest rating history
  - user.status?handle={handle}&from=1&count=N -> recent submissions
"""
from datetime import datetime, timezone
from typing import List

import requests

from app.adapters.base_adapter import (
    BasePlatformAdapter,
    AdapterError,
    NormalizedStats,
)
from app.constants import Platform

CF_API_BASE = "https://codeforces.com/api"
REQUEST_TIMEOUT_SECONDS = 10


class CodeforcesAdapter(BasePlatformAdapter):
    platform_name = Platform.CODEFORCES

    def verify_handle_exists(self, handle: str) -> bool:
        try:
            data = self._get("user.info", {"handles": handle})
        except AdapterError:
            return False
        return bool(data)

    def fetch_stats(self, handle: str) -> NormalizedStats:
        info = self._get_user_info(handle)
        rating_changes = self._get_rating_history(handle)

        # Fetch one large page of submission history and derive both the
        # recent-activity feed and the solved count from it, rather than
        # making two separate calls — Codeforces rate-limits to 1 req/2s.
        all_submissions = self._get_status(handle, count=10000)
        recent_submissions = self._normalize_submissions(all_submissions[:20])
        solved_count = self._count_solved(all_submissions)

        return {
            "platform": self.platform_name,
            "username": handle,
            "rating": info.get("rating"),
            "max_rating": info.get("maxRating"),
            "rank": info.get("rank"),
            "solved": solved_count,
            "contests": rating_changes,
            "recentSubmissions": recent_submissions,
            "heatmap": [],  # Codeforces has no native heatmap endpoint; derived elsewhere if needed.
            "ratingHistory": rating_changes,
        }

    # -- internal helpers -------------------------------------------------

    def _get(self, method: str, params: dict) -> dict:
        try:
            response = requests.get(
                f"{CF_API_BASE}/{method}", params=params, timeout=REQUEST_TIMEOUT_SECONDS
            )
        except requests.RequestException as exc:
            raise AdapterError(f"Network error calling Codeforces {method}: {exc}") from exc

        try:
            payload = response.json()
        except ValueError as exc:
            raise AdapterError(f"Codeforces {method} returned non-JSON response") from exc

        if payload.get("status") != "OK":
            comment = payload.get("comment", "Unknown error")
            handle_not_found = "not found" in comment.lower()
            raise AdapterError(
                f"Codeforces {method} failed: {comment}", handle_not_found=handle_not_found
            )

        return payload.get("result")

    def _get_user_info(self, handle: str) -> dict:
        result = self._get("user.info", {"handles": handle})
        if not result:
            raise AdapterError(f"No Codeforces user found for handle '{handle}'", handle_not_found=True)
        return result[0]

    def _get_rating_history(self, handle: str) -> List[dict]:
        try:
            result = self._get("user.rating", {"handle": handle})
        except AdapterError:
            # A valid handle with zero rated contests still returns OK with an
            # empty list from Codeforces, so this branch is for genuine failures.
            return []

        return [
            {
                "name": entry.get("contestName"),
                "rating_before": entry.get("oldRating"),
                "rating_after": entry.get("newRating"),
                "rank": entry.get("rank"),
                "contest_date": datetime.fromtimestamp(
                    entry.get("ratingUpdateTimeSeconds", 0), tz=timezone.utc
                ).isoformat(),
            }
            for entry in result
        ]

    def _get_status(self, handle: str, count: int = 10000) -> List[dict]:
        try:
            return self._get("user.status", {"handle": handle, "from": 1, "count": count})
        except AdapterError:
            return []

    def _normalize_submissions(self, submissions: List[dict]) -> List[dict]:
        normalized = []
        for entry in submissions:
            problem = entry.get("problem", {})
            problem_name = problem.get("name", "Unknown")
            contest_id = problem.get("contestId")
            index = problem.get("index", "")
            problem_url = (
                f"https://codeforces.com/problemset/problem/{contest_id}/{index}"
                if contest_id and index
                else None
            )
            normalized.append(
                {
                    "problem_name": problem_name,
                    "verdict": entry.get("verdict", "UNKNOWN"),
                    "language": entry.get("programmingLanguage"),
                    "submitted_at": datetime.fromtimestamp(
                        entry.get("creationTimeSeconds", 0), tz=timezone.utc
                    ).isoformat(),
                    "problem_url": problem_url,
                }
            )
        return normalized

    @staticmethod
    def _count_solved(submissions: List[dict]) -> int:
        """
        Codeforces has no direct 'solved count' endpoint — it's derived from
        unique accepted problems in the submission history.
        """
        solved_keys = set()
        for entry in submissions:
            if entry.get("verdict") == "OK":
                problem = entry.get("problem", {})
                key = (problem.get("contestId"), problem.get("index"))
                solved_keys.add(key)
        return len(solved_keys)
