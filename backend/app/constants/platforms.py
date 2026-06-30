"""
Shared constants. Centralizing the platform list here means adding a new
platform later (AtCoder, HackerRank, ...) touches this file plus one new
adapter — never the models, routes, or frontend components.
"""


class Platform:
    CODEFORCES = "codeforces"
    LEETCODE = "leetcode"
    CODECHEF = "codechef"
    GEEKSFORGEEKS = "geeksforgeeks"

    ALL = [CODEFORCES, LEETCODE, CODECHEF, GEEKSFORGEEKS]

    # Platforms not yet implemented but accounted for in the architecture.
    PLANNED = ["atcoder", "hackerrank", "hackerearth", "cses", "spoj"]


class SyncStatus:
    PENDING = "pending"
    SYNCING = "syncing"
    SUCCESS = "success"
    FAILED = "failed"

    ALL = [PENDING, SYNCING, SUCCESS, FAILED]
