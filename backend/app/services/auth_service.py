"""Kayıt ve giriş iş kuralları."""
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.core.exceptions import AuthenticationError, ConflictError
from app.core.security import create_token, hash_password, verify_password
from app.models.entities import User
from app.repositories.user_repository import UserRepository
from app.schemas.dto import AuthResponse, UserResponse


def to_user_response(user: User) -> UserResponse:
    return UserResponse(id=user.id, username=user.username, full_name=user.full_name, role=user.role)


class AuthService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.users = UserRepository(session)

    def create_user(self, username: str, full_name: str, password: str, role: str = "customer") -> User:
        username = username.lower()
        if self.users.find_by_username(username):
            raise ConflictError("Bu kullanıcı adı zaten alınmış.")
        user = User(username=username, full_name=full_name, password_hash=hash_password(password), role=role)
        try:
            self.users.add(user)
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise ConflictError("Bu kullanıcı adı zaten alınmış.") from None
        return user

    def register(self, username: str, full_name: str, password: str) -> AuthResponse:
        return self._authenticated(self.create_user(username, full_name, password))

    def login(self, username: str, password: str) -> AuthResponse:
        user = self.users.find_by_username(username.lower())
        if user is None or not verify_password(password, user.password_hash):
            raise AuthenticationError("Kullanıcı adı veya parola hatalı.")
        return self._authenticated(user)

    @staticmethod
    def _authenticated(user: User) -> AuthResponse:
        return AuthResponse(token=create_token(user.id), user=to_user_response(user))
