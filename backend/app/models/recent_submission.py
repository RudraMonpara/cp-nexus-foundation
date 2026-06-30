import uuid

from app.extensions import db
from app.models.user import utcnow


class RecentSubmission(db.Model):
    """Latest submissions, used to power the activity feed widget."""

    __tablename__ = "recent_submissions"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    platform_handle_id = db.Column(
        db.String(36), db.ForeignKey("platform_handles.id", ondelete="CASCADE"), nullable=False
    )

    problem_name = db.Column(db.String(255), nullable=False)
    verdict = db.Column(db.String(50), nullable=False)  # AC, WA, TLE, CE, RE, etc.
    language = db.Column(db.String(50), nullable=True)
    submitted_at = db.Column(db.DateTime(timezone=True), nullable=False)
    problem_url = db.Column(db.String(512), nullable=True)

    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    def to_dict(self) -> dict:
        return {
            "problem_name": self.problem_name,
            "verdict": self.verdict,
            "language": self.language,
            "submitted_at": self.submitted_at.isoformat() if self.submitted_at else None,
            "problem_url": self.problem_url,
        }

    def __repr__(self) -> str:
        return f"<RecentSubmission {self.problem_name} {self.verdict}>"
