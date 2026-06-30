from flask_jwt_extended import create_access_token

from app.repositories import UserRepository
from app.models import User


class AuthError(Exception):
    """Raised for auth failures the API layer should turn into 4xx responses."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.status_code = status_code


class AuthService:
    @staticmethod
    def register(email: str, username: str, password: str, full_name: str = None) -> dict:
        if UserRepository.get_by_email(email):
            raise AuthError("An account with this email already exists.", 409)
        if UserRepository.get_by_username(username):
            raise AuthError("This username is already taken.", 409)

        user = UserRepository.create(
            email=email, username=username, password=password, full_name=full_name
        )
        token = create_access_token(identity=user.id)
        return {"user": user.to_dict(), "access_token": token}

    @staticmethod
    def login(email: str, password: str) -> dict:
        user = UserRepository.get_by_email(email)
        if user is None or not user.check_password(password):
            raise AuthError("Invalid email or password.", 401)
        if not user.is_active:
            raise AuthError("This account has been deactivated.", 403)

        token = create_access_token(identity=user.id)
        return {"user": user.to_dict(), "access_token": token}

    @staticmethod
    def get_current_user(user_id: str) -> User:
        user = UserRepository.get_by_id(user_id)
        if user is None:
            raise AuthError("User not found.", 404)
        return user
