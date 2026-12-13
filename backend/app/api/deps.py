"""FastAPI bağımlılıkları: veritabanı oturumu ve kimlik doğrulama."""
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel import Session

from app.core.database import DatabaseManager
from app.core.exceptions import AuthenticationError, PermissionDeniedError
from app.core.security import read_token
from app.models.entities import User

bearer = HTTPBearer(auto_error=False)


def get_session() -> Iterator[Session]:
    with DatabaseManager().session() as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


def get_current_user(
    session: SessionDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> User:
    user_id = read_token(credentials.credentials) if credentials else None
    user = session.get(User, user_id) if user_id is not None else None
    if user is None:
        raise AuthenticationError("Oturumunuz geçersiz. Lütfen tekrar giriş yapın.")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_admin(user: CurrentUser) -> User:
    if user.role != "admin":
        raise PermissionDeniedError("Bu işlem için yönetici yetkisi gerekir.")
    return user
