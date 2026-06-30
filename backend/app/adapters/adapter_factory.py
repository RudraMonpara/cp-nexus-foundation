"""
Maps a platform string to its adapter instance. Services call get_adapter(platform)
and never import a concrete adapter class directly — that's what lets a new
platform get added by registering it here, with zero changes to services,
routes, or the frontend.
"""
from app.adapters.base_adapter import BasePlatformAdapter
from app.adapters.codeforces_adapter import CodeforcesAdapter
from app.adapters.leetcode_adapter import LeetCodeAdapter
from app.constants import Platform

_ADAPTER_REGISTRY = {
    Platform.CODEFORCES: CodeforcesAdapter,
    Platform.LEETCODE: LeetCodeAdapter,
    # Platform.CODECHEF: CodeChefAdapter,        # added in Phase 2 continuation
    # Platform.GEEKSFORGEEKS: GfgAdapter,        # added in Phase 2 continuation
}


def get_adapter(platform: str) -> BasePlatformAdapter:
    adapter_class = _ADAPTER_REGISTRY.get(platform)
    if adapter_class is None:
        raise ValueError(
            f"No adapter registered for platform '{platform}'. "
            f"Available: {list(_ADAPTER_REGISTRY.keys())}"
        )
    return adapter_class()


def is_platform_supported(platform: str) -> bool:
    return platform in _ADAPTER_REGISTRY
