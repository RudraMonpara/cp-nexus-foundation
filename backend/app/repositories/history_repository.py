from typing import List
from datetime import datetime

from app.extensions import db
from app.models import RatingHistory, RecentSubmission


def _parse_iso(value):
    """Accepts either a datetime or an ISO string and returns a datetime, or None."""
    if value is None or isinstance(value, datetime):
        return value
    try:
        return datetime.fromisoformat(value)
    except (ValueError, TypeError):
        return None


class RatingHistoryRepository:
    @staticmethod
    def list_by_platform_handle(platform_handle_id: str) -> List[RatingHistory]:
        return (
            RatingHistory.query.filter_by(platform_handle_id=platform_handle_id)
            .order_by(RatingHistory.contest_date.asc())
            .all()
        )

    @staticmethod
    def bulk_upsert(platform_handle_id: str, contests: List[dict]) -> None:
        """
        Upsert contest rating entries by (platform_handle_id, contest_name).
        Called after every successful sync with the normalized contest list.
        """
        existing = {
            row.contest_name: row
            for row in RatingHistory.query.filter_by(
                platform_handle_id=platform_handle_id
            ).all()
        }

        for entry in contests:
            name = entry.get("name") or entry.get("contest_name")
            contest_date = _parse_iso(entry.get("contest_date"))
            if not name or contest_date is None:
                # contest_date is non-nullable; skip malformed entries rather
                # than letting the commit fail for the whole batch.
                continue

            row = existing.get(name)
            if row is None:
                row = RatingHistory(
                    platform_handle_id=platform_handle_id, contest_name=name
                )
                db.session.add(row)

            row.rating_before = entry.get("rating_before")
            row.rating_after = entry.get("rating_after")
            row.rank = entry.get("rank")
            row.contest_date = contest_date

        db.session.commit()


class RecentSubmissionRepository:
    @staticmethod
    def list_by_platform_handle(platform_handle_id: str, limit: int = 20) -> List[RecentSubmission]:
        return (
            RecentSubmission.query.filter_by(platform_handle_id=platform_handle_id)
            .order_by(RecentSubmission.submitted_at.desc())
            .limit(limit)
            .all()
        )

    @staticmethod
    def replace_recent(platform_handle_id: str, submissions: List[dict]) -> None:
        """
        Replace the cached recent-submissions feed for this handle. Submissions
        churn fast and have no stable external ID across platforms, so a
        delete-and-recreate on each sync is simpler and safer than diffing.
        """
        RecentSubmission.query.filter_by(
            platform_handle_id=platform_handle_id
        ).delete()

        for entry in submissions:
            submitted_at = _parse_iso(entry.get("submitted_at"))
            if submitted_at is None:
                continue
            db.session.add(
                RecentSubmission(
                    platform_handle_id=platform_handle_id,
                    problem_name=entry.get("problem_name", "Unknown"),
                    verdict=entry.get("verdict", "UNKNOWN"),
                    language=entry.get("language"),
                    submitted_at=submitted_at,
                    problem_url=entry.get("problem_url"),
                )
            )

        db.session.commit()
