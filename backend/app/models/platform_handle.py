import uuid

from app.extensions import db
from app.models.user import utcnow
from app.constants import Platform


class PlatformHandle(db.Model):
    """
    Links a user to their username on a given platform (e.g. user "rudra"
    + platform "codeforces" + handle "rudra_cf"). One row per user-platform pair.
    """

    __tablename__ = "platform_handles"
    __table_args__ = (
        db.UniqueConstraint("user_id", "platform", name="uq_user_platform"),
    )

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(
        db.String(36), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    platform = db.Column(db.String(30), nullable=False)
    handle = db.Column(db.String(100), nullable=False)
    is_verified = db.Column(db.Boolean, default=False, nullable=False)

    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    cached_stat = db.relationship(
        "CachedStat",
        backref="platform_handle",
        uselist=False,
        cascade="all, delete-orphan",
    )
    rating_history = db.relationship(
        "RatingHistory", backref="platform_handle", cascade="all, delete-orphan"
    )
    recent_submissions = db.relationship(
        "RecentSubmission", backref="platform_handle", cascade="all, delete-orphan"
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "platform": self.platform,
            "handle": self.handle,
            "is_verified": self.is_verified,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return f"<PlatformHandle {self.platform}:{self.handle}>"
