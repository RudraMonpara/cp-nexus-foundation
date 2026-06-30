from typing import Optional

from app.extensions import db
from app.models import User


class UserRepository:
    """Pure data access for User. No business rules here — that's the service layer."""

    @staticmethod
    def get_by_id(user_id: str) -> Optional[User]:
        return db.session.get(User, user_id)

    @staticmethod
    def get_by_email(email: str) -> Optional[User]:
        return User.query.filter_by(email=email.lower()).first()

    @staticmethod
    def get_by_username(username: str) -> Optional[User]:
        return User.query.filter_by(username=username).first()

    @staticmethod
    def create(email: str, username: str, password: str, full_name: Optional[str] = None) -> User:
        user = User(email=email.lower(), username=username, full_name=full_name)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user
