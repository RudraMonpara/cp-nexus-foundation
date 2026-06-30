"""
Every platform adapter implements this interface and returns data in the
SAME normalized shape, regardless of whether the source is a clean REST API
(Codeforces), a GraphQL API (LeetCode), or HTML scraping (CodeChef, GfG).

The frontend, services, and repositories never know which platform they're
talking to — they only know this shape. That's what lets new platforms get
added later without touching anything above the adapter layer.
"""
from abc import ABC, abstractmethod
from typing import TypedDict, List


class NormalizedContest(TypedDict, total=False):
    name: str
    rating_before: int
    rating_after: int
    rank: int
    contest_date: str  # ISO datetime


class NormalizedSubmission(TypedDict, total=False):
    problem_name: str
    verdict: str
    language: str
    submitted_at: str  # ISO datetime
    problem_url: str


class NormalizedStats(TypedDict, total=False):
    platform: str
    username: str
    rating: int
    max_rating: int
    rank: str
    solved: int
    contests: List[NormalizedContest]
    recentSubmissions: List[NormalizedSubmission]
    heatmap: List[dict]
    ratingHistory: List[NormalizedContest]


class AdapterError(Exception):
    """Raised when an adapter cannot fetch or parse data for a handle."""

    def __init__(self, message: str, *, handle_not_found: bool = False):
        super().__init__(message)
        self.handle_not_found = handle_not_found


class BasePlatformAdapter(ABC):
    """Abstract base every concrete platform adapter must implement."""

    platform_name: str

    @abstractmethod
    def fetch_stats(self, handle: str) -> NormalizedStats:
        """
        Fetch and normalize all stats for the given handle on this platform.
        Must raise AdapterError (with handle_not_found=True if appropriate)
        rather than letting platform-specific exceptions leak upward.
        """
        raise NotImplementedError

    @abstractmethod
    def verify_handle_exists(self, handle: str) -> bool:
        """Lightweight existence check, used when a user links a new handle."""
        raise NotImplementedError
