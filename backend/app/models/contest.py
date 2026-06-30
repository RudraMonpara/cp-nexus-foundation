import uuid

from app.extensions import db
from app.models.user import utcnow


class Contest(db.Model):
    """
    Global contest catalog, shared across all users (not user-scoped).
    clist_id deduplicates contests pulled from Clist.by against any contests
    we also see directly via a platform's own API.
    """

    __tablename__ = "contests"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    clist_id = db.Column(db.String(50), unique=True, nullable=True, index=True)

    name = db.Column(db.String(255), nullable=False)
    platform = db.Column(db.String(30), nullable=False, index=True)
    start_time = db.Column(db.DateTime(timezone=True), nullable=False, index=True)
    end_time = db.Column(db.DateTime(timezone=True), nullable=False)
    duration_seconds = db.Column(db.Integer, nullable=False)
    url = db.Column(db.String(512), nullable=True)

    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "platform": self.platform,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_seconds": self.duration_seconds,
            "url": self.url,
        }

    def __repr__(self) -> str:
        return f"<Contest {self.name} ({self.platform})>"
