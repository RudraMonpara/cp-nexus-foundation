from typing import Optional, List

from app.extensions import db
from app.models import PlatformHandle


class PlatformHandleRepository:
    @staticmethod
    def get_by_id(handle_id: str) -> Optional[PlatformHandle]:
        return db.session.get(PlatformHandle, handle_id)

    @staticmethod
    def get_by_user_and_platform(user_id: str, platform: str) -> Optional[PlatformHandle]:
        return PlatformHandle.query.filter_by(user_id=user_id, platform=platform).first()

    @staticmethod
    def list_by_user(user_id: str) -> List[PlatformHandle]:
        return PlatformHandle.query.filter_by(user_id=user_id).all()

    @staticmethod
    def create(user_id: str, platform: str, handle: str) -> PlatformHandle:
        record = PlatformHandle(user_id=user_id, platform=platform, handle=handle)
        db.session.add(record)
        db.session.commit()
        return record

    @staticmethod
    def update_handle(platform_handle: PlatformHandle, new_handle: str) -> PlatformHandle:
        platform_handle.handle = new_handle
        db.session.commit()
        return platform_handle

    @staticmethod
    def delete(platform_handle: PlatformHandle) -> None:
        db.session.delete(platform_handle)
        db.session.commit()
