"""
Phase 7 — LeetCode Adapter Unit Tests
Run with: python test_leetcode_adapter.py
"""
import os
import sys

# Bootstrap path so we can import app without a live DB
sys.path.insert(0, os.path.dirname(__file__))
os.environ.setdefault("DATABASE_URL", "postgresql://x:x@localhost/x")
os.environ.setdefault("SECRET_KEY", "test-secret")
os.environ.setdefault("JWT_SECRET_KEY", "test-jwt-secret")

from unittest.mock import patch, MagicMock

import requests as req

from app.adapters.leetcode_adapter import LeetCodeAdapter
from app.adapters.base_adapter import AdapterError

lc = LeetCodeAdapter()
passed = 0
failed = 0


def ok(msg):
    global passed
    passed += 1
    print(f"[OK]   {msg}")


def fail(msg):
    global failed
    failed += 1
    print(f"[FAIL] {msg}")


def mock_resp(data, status=200):
    r = MagicMock()
    r.status_code = status
    r.json.return_value = {"data": data}
    return r


# ------------------------------------------------------------------
# TEST 1: verify_handle_exists — user found
# ------------------------------------------------------------------
with patch("app.adapters.leetcode_adapter.requests.post") as mp:
    mp.return_value = mock_resp({"matchedUser": {"username": "tourist"}})
    result = lc.verify_handle_exists("tourist")
    assert result is True
    ok("verify_handle_exists(existing user) -> True")

# ------------------------------------------------------------------
# TEST 2: verify_handle_exists — null matchedUser
# ------------------------------------------------------------------
with patch("app.adapters.leetcode_adapter.requests.post") as mp:
    mp.return_value = mock_resp({"matchedUser": None})
    result = lc.verify_handle_exists("nobody")
    assert result is False
    ok("verify_handle_exists(null matchedUser) -> False")

# ------------------------------------------------------------------
# TEST 3: verify_handle_exists — network error (graceful)
# ------------------------------------------------------------------
with patch("app.adapters.leetcode_adapter.requests.post") as mp:
    mp.side_effect = req.RequestException("timeout")
    result = lc.verify_handle_exists("x")
    assert result is False
    ok("verify_handle_exists(network error) -> False (graceful)")

# ------------------------------------------------------------------
# TEST 4: fetch_stats — user with no contest history
# ------------------------------------------------------------------
no_contest_data = {
    "matchedUser": {
        "username": "coder123",
        "profile": {"ranking": 50000},
        "submitStats": {"acSubmissionNum": [
            {"difficulty": "All", "count": 300},
            {"difficulty": "Easy", "count": 150},
        ]},
    },
    "userContestRanking": None,
    "userContestRankingHistory": [],
    "recentAcSubmissionList": [],
}
with patch("app.adapters.leetcode_adapter.requests.post") as mp:
    mp.return_value = mock_resp(no_contest_data)
    stats = lc.fetch_stats("coder123")
    assert stats["platform"] == "leetcode"
    assert stats["username"] == "coder123"
    assert stats["solved"] == 300
    assert stats["rating"] is None
    assert stats["max_rating"] is None
    assert stats["rank"] is None
    assert stats["contests"] == []
    assert stats["ratingHistory"] == []
    ok("fetch_stats(no contests) -> correct normalized shape, all nulls safe")

# ------------------------------------------------------------------
# TEST 5: fetch_stats — user with contest history, unattended entries skipped
# ------------------------------------------------------------------
with_contest_data = {
    "matchedUser": {
        "username": "tourist",
        "profile": {"ranking": 1},
        "submitStats": {"acSubmissionNum": [{"difficulty": "All", "count": 2700}]},
    },
    "userContestRanking": {
        "attendedContestsCount": 3,
        "rating": 2800.0,
        "globalRanking": 5,
        "topPercentage": 0.01,
    },
    "userContestRankingHistory": [
        {"attended": True, "rating": 1500.0, "ranking": 200, "trendDirection": "UP",
         "contest": {"title": "Weekly 1", "startTime": 1600000000}},
        {"attended": False, "rating": 1500.0, "ranking": 0, "trendDirection": None,
         "contest": {"title": "Biweekly 1", "startTime": 1600050000}},  # skipped
        {"attended": True, "rating": 2000.0, "ranking": 50, "trendDirection": "UP",
         "contest": {"title": "Weekly 2", "startTime": 1600100000}},
        {"attended": True, "rating": 2800.0, "ranking": 5, "trendDirection": "UP",
         "contest": {"title": "Weekly 3", "startTime": 1600200000}},
    ],
    "recentAcSubmissionList": [
        {"title": "Two Sum", "titleSlug": "two-sum", "timestamp": "1700000000"},
        {"title": "LRU Cache", "titleSlug": "lru-cache", "timestamp": None},
    ],
}
with patch("app.adapters.leetcode_adapter.requests.post") as mp:
    mp.return_value = mock_resp(with_contest_data)
    stats = lc.fetch_stats("tourist")
    assert stats["rating"] == 2800
    assert stats["max_rating"] == 2800
    assert stats["rank"] == "#5"
    assert stats["solved"] == 2700
    history = stats["contests"]
    assert len(history) == 3, f"Expected 3 attended, got {len(history)} (unattended should be skipped)"
    # rating_before chain
    assert history[0]["rating_before"] is None
    assert history[0]["rating_after"] == 1500
    assert history[0]["name"] == "Weekly 1"
    assert history[1]["rating_before"] == 1500
    assert history[1]["rating_after"] == 2000
    assert history[2]["rating_before"] == 2000
    assert history[2]["rating_after"] == 2800
    # submissions
    subs = stats["recentSubmissions"]
    assert len(subs) == 2
    assert subs[0]["verdict"] == "AC"
    assert subs[0]["problem_url"] == "https://leetcode.com/problems/two-sum/"
    assert subs[1]["submitted_at"] is None  # null timestamp handled
    ok("fetch_stats(contests+subs) -> rating chain, unattended skip, subs normalization all correct")

# ------------------------------------------------------------------
# TEST 6: fetch_stats — null matchedUser raises AdapterError(handle_not_found)
# ------------------------------------------------------------------
with patch("app.adapters.leetcode_adapter.requests.post") as mp:
    mp.return_value = mock_resp({
        "matchedUser": None,
        "userContestRanking": None,
        "userContestRankingHistory": [],
        "recentAcSubmissionList": [],
    })
    try:
        lc.fetch_stats("ghost")
        fail("Should have raised AdapterError for null matchedUser")
    except AdapterError as e:
        assert e.handle_not_found is True
        ok("fetch_stats(null matchedUser) -> AdapterError(handle_not_found=True)")

# ------------------------------------------------------------------
# TEST 7: HTTP error propagates as AdapterError
# ------------------------------------------------------------------
with patch("app.adapters.leetcode_adapter.requests.post") as mp:
    mp.return_value = MagicMock(status_code=429)
    try:
        lc.fetch_stats("x")
        fail("Should have raised AdapterError on HTTP 429")
    except AdapterError:
        ok("fetch_stats(HTTP 429) -> AdapterError raised correctly")

# ------------------------------------------------------------------
# TEST 8: GraphQL error payload raises AdapterError with message
# ------------------------------------------------------------------
with patch("app.adapters.leetcode_adapter.requests.post") as mp:
    r = MagicMock()
    r.status_code = 200
    r.json.return_value = {"errors": [{"message": "Rate limit exceeded"}]}
    mp.return_value = r
    try:
        lc.fetch_stats("x")
        fail("Should have raised AdapterError on GraphQL error payload")
    except AdapterError as e:
        assert "Rate limit exceeded" in str(e)
        ok("fetch_stats(GraphQL error payload) -> AdapterError with correct message")

# ------------------------------------------------------------------
# TEST 9: _derive_max_rating — peak is not current
# ------------------------------------------------------------------
history_for_max = [
    {"rating_after": 1800, "rating_before": None, "name": "A", "rank": 10, "contest_date": None},
    {"rating_after": 2200, "rating_before": 1800, "name": "B", "rank": 5, "contest_date": None},
    {"rating_after": 2000, "rating_before": 2200, "name": "C", "rank": 8, "contest_date": None},
]
max_r = LeetCodeAdapter._derive_max_rating(history_for_max, 2000.0)
assert max_r == 2200, f"Expected 2200, got {max_r}"
ok("_derive_max_rating(peak != current) -> 2200 correctly identified")

# ------------------------------------------------------------------
# TEST 10: _derive_max_rating — empty history, no rating
# ------------------------------------------------------------------
max_r2 = LeetCodeAdapter._derive_max_rating([], None)
assert max_r2 is None
ok("_derive_max_rating(empty, no rating) -> None")

# ------------------------------------------------------------------
# TEST 11: Codeforces adapter regression — still loads and has same interface
# ------------------------------------------------------------------
from app.adapters.codeforces_adapter import CodeforcesAdapter
cf = CodeforcesAdapter()
assert hasattr(cf, "verify_handle_exists")
assert hasattr(cf, "fetch_stats")
assert cf.platform_name == "codeforces"
ok("CodeforcesAdapter regression: interface intact, platform_name=codeforces")

# ------------------------------------------------------------------
# TEST 12: adapter_factory — unknown platform raises ValueError
# ------------------------------------------------------------------
from app.adapters.adapter_factory import get_adapter
try:
    get_adapter("nonexistent_platform")
    fail("Should have raised ValueError for unknown platform")
except ValueError as e:
    assert "nonexistent_platform" in str(e)
    ok("get_adapter(unknown) -> ValueError with platform name in message")

# ------------------------------------------------------------------
print()
print(f"{'='*50}")
print(f"  RESULTS: {passed} passed, {failed} failed")
print(f"{'='*50}")
if failed:
    sys.exit(1)
