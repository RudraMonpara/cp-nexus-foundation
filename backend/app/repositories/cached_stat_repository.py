from typing import Optional
from datetime import datetime, timezone

from app.extensions import db
from app.models import CachedStat
from app.constants import SyncStatus


class CachedStatRepository:
    @staticmethod
    def get_by_platform_handle(platform_handle_id: str) -> Optional[CachedStat]:
        return CachedStat.query.filter_by(platform_handle_id=platform_handle_id).first()

    @staticmethod
    def upsert_success(platform_handle_id: str, normalized_data: dict) -> CachedStat:
        """Write a successful sync result, creating the row if it doesn't exist yet."""
        stat = CachedStatRepository.get_by_platform_handle(platform_handle_id)
        if stat is None:
            stat = CachedStat(platform_handle_id=platform_handle_id)
            db.session.add(stat)

        stat.rating = normalized_data.get("rating")
        stat.max_rating = normalized_data.get("max_rating")
        stat.rank = normalized_data.get("rank")
        stat.solved_count = normalized_data.get("solved", 0)
        stat.contest_count = len(normalized_data.get("contests", []) or [])
        stat.extra_data = {
            "recentSubmissions": normalized_data.get("recentSubmissions", []),
            "heatmap": normalized_data.get("heatmap", []),
        }
        stat.sync_status = SyncStatus.SUCCESS
        stat.last_error = None
        stat.last_synced_at = datetime.now(timezone.utc)

        db.session.commit()
        return stat

    @staticmethod
    def mark_failed(platform_handle_id: str, error_message: str) -> CachedStat:
        stat = CachedStatRepository.get_by_platform_handle(platform_handle_id)
        if stat is None:
            stat = CachedStat(platform_handle_id=platform_handle_id)
            db.session.add(stat)

        stat.sync_status = SyncStatus.FAILED
        stat.last_error = error_message[:2000]  # guard against runaway tracebacks
        db.session.commit()
        return stat

    @staticmethod
    def mark_syncing(platform_handle_id: str) -> CachedStat:
        stat = CachedStatRepository.get_by_platform_handle(platform_handle_id)
        if stat is None:
            stat = CachedStat(platform_handle_id=platform_handle_id)
            db.session.add(stat)

        stat.sync_status = SyncStatus.SYNCING
        db.session.commit()
        return stat
