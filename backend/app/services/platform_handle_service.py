from app.repositories import PlatformHandleRepository
from app.adapters import get_adapter, is_platform_supported, AdapterError


class PlatformHandleError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.status_code = status_code


class PlatformHandleService:
    @staticmethod
    def link_handle(user_id: str, platform: str, handle: str) -> dict:
        if not is_platform_supported(platform):
            raise PlatformHandleError(f"Platform '{platform}' is not yet supported.", 400)

        if PlatformHandleRepository.get_by_user_and_platform(user_id, platform):
            raise PlatformHandleError(
                f"You've already linked a {platform} handle. Remove it first to link a different one.",
                409,
            )

        adapter = get_adapter(platform)
        try:
            exists = adapter.verify_handle_exists(handle)
        except AdapterError as exc:
            raise PlatformHandleError(f"Could not verify handle: {exc}", 502) from exc

        if not exists:
            raise PlatformHandleError(
                f"Could not find handle '{handle}' on {platform}. Check the spelling and try again.",
                404,
            )

        record = PlatformHandleRepository.create(user_id, platform, handle)
        return record.to_dict()

    @staticmethod
    def list_handles(user_id: str) -> list:
        records = PlatformHandleRepository.list_by_user(user_id)
        return [record.to_dict() for record in records]

    @staticmethod
    def unlink_handle(user_id: str, platform: str) -> None:
        record = PlatformHandleRepository.get_by_user_and_platform(user_id, platform)
        if record is None:
            raise PlatformHandleError(f"No {platform} handle linked to this account.", 404)
        PlatformHandleRepository.delete(record)
