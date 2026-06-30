import uuid

from app.extensions import db
from app.models.user import utcnow
from app.constants import SyncStatus


class CachedStat(db.Model):
    """
    Cached, normalized snapshot of a user's stats on one platform. This is
    what the dashboard reads from — never the live platform API/scraper
    directly. Refreshed by the adapter sync flow (see services/sync_service.py)
    on a TTL controlled by STATS_CACHE_TTL_MINUTES.
    """

    __tablename__ = "cached_stats"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    platform_handle_id = db.Column(
        db.String(36),
        db.ForeignKey("platform_handles.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )

    # Normalized fields — same shape regardless of source platform.
    rating = db.Column(db.Integer, nullable=True)
    max_rating = db.Column(db.Integer, nullable=True)
    rank = db.Column(db.String(50), nullable=True)
    solved_count = db.Column(db.Integer, default=0, nullable=False)
    contest_count = db.Column(db.Integer, default=0, nullable=False)

    # Raw normalized payload (problem distribution, topic tags, etc.) — kept
    # as JSON so platform-specific extras don't force schema migrations.
    extra_data = db.Column(db.JSON, nullable=True)

    sync_status = db.Column(
        db.String(20), default=SyncStatus.PENDING, nullable=False
    )
    last_error = db.Column(db.Text, nullable=True)
    last_synced_at = db.Column(db.DateTime(timezone=True), nullable=True)

    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    def to_dict(self) -> dict:
        return {
            "rating": self.rating,
            "max_rating": self.max_rating,
            "rank": self.rank,
            "solved_count": self.solved_count,
            "contest_count": self.contest_count,
            "extra_data": self.extra_data,
            "sync_status": self.sync_status,
            "last_error": self.last_error,
            "last_synced_at": self.last_synced_at.isoformat()
            if self.last_synced_at
            else None,
        }

    def __repr__(self) -> str:
        return f"<CachedStat platform_handle={self.platform_handle_id} status={self.sync_status}>"
