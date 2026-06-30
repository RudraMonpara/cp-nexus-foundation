import uuid

from app.extensions import db
from app.models.user import utcnow


class RatingHistory(db.Model):
    """One row per contest a user participated in, for rating-over-time charts."""

    __tablename__ = "rating_history"
    __table_args__ = (
        db.UniqueConstraint(
            "platform_handle_id", "contest_name", name="uq_handle_contest"
        ),
    )

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    platform_handle_id = db.Column(
        db.String(36), db.ForeignKey("platform_handles.id", ondelete="CASCADE"), nullable=False
    )

    contest_name = db.Column(db.String(255), nullable=False)
    rating_before = db.Column(db.Integer, nullable=True)
    rating_after = db.Column(db.Integer, nullable=True)
    rank = db.Column(db.Integer, nullable=True)
    contest_date = db.Column(db.DateTime(timezone=True), nullable=False)

    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    def to_dict(self) -> dict:
        return {
            "contest_name": self.contest_name,
            "rating_before": self.rating_before,
            "rating_after": self.rating_after,
            "rank": self.rank,
            "contest_date": self.contest_date.isoformat() if self.contest_date else None,
        }

    def __repr__(self) -> str:
        return f"<RatingHistory {self.contest_name}>"
