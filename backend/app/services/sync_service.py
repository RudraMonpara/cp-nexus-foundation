from datetime import datetime, timezone, timedelta

from flask import current_app

from app.repositories import (
    PlatformHandleRepository,
    CachedStatRepository,
    RatingHistoryRepository,
    RecentSubmissionRepository,
)
from app.adapters import get_adapter, is_platform_supported, AdapterError


class SyncError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.status_code = status_code


class SyncService:
    """
    Implements: if cached data is fresher than STATS_CACHE_TTL_MINUTES, serve
    the cache; otherwise call the platform adapter, persist, and return fresh
    data. This is the only place that decides whether to hit a live platform.
    """

    @staticmethod
    def get_stats(user_id: str, platform: str, force: bool = False) -> dict:
        handle_record = PlatformHandleRepository.get_by_user_and_platform(user_id, platform)
        if handle_record is None:
            raise SyncError(f"No {platform} handle linked to this account.", 404)

        cached = CachedStatRepository.get_by_platform_handle(handle_record.id)

        if not force and cached and cached.last_synced_at:
            ttl_minutes = current_app.config.get("STATS_CACHE_TTL_MINUTES", 15)
            age = datetime.now(timezone.utc) - cached.last_synced_at
            if age < timedelta(minutes=ttl_minutes):
                return cached.to_dict()

        return SyncService._sync_from_platform(handle_record)

    @staticmethod
    def force_sync(user_id: str, platform: str) -> dict:
        handle_record = PlatformHandleRepository.get_by_user_and_platform(user_id, platform)
        if handle_record is None:
            raise SyncError(f"No {platform} handle linked to this account.", 404)
        return SyncService._sync_from_platform(handle_record)

    @staticmethod
    def _sync_from_platform(handle_record) -> dict:
        if not is_platform_supported(handle_record.platform):
            raise SyncError(f"Platform '{handle_record.platform}' is not yet supported.", 400)

        CachedStatRepository.mark_syncing(handle_record.id)
        adapter = get_adapter(handle_record.platform)

        try:
            normalized = adapter.fetch_stats(handle_record.handle)
        except AdapterError as exc:
            CachedStatRepository.mark_failed(handle_record.id, str(exc))
            raise SyncError(f"Sync failed: {exc}", 502) from exc

        stat = CachedStatRepository.upsert_success(handle_record.id, normalized)
        RatingHistoryRepository.bulk_upsert(
            handle_record.id, normalized.get("contests", [])
        )
        RecentSubmissionRepository.replace_recent(
            handle_record.id, normalized.get("recentSubmissions", [])
        )

        return stat.to_dict()
