"""
All models are imported here so that:
  1. `from app.models import User, PlatformHandle, ...` works cleanly elsewhere.
  2. Flask-Migrate's autogenerate can discover every model via db.metadata,
     since SQLAlchemy only registers a model once its module is imported.
"""
from app.models.user import User
from app.models.platform_handle import PlatformHandle
from app.models.cached_stat import CachedStat
from app.models.rating_history import RatingHistory
from app.models.recent_submission import RecentSubmission
from app.models.contest import Contest

__all__ = [
    "User",
    "PlatformHandle",
    "CachedStat",
    "RatingHistory",
    "RecentSubmission",
    "Contest",
]
