from fastapi import APIRouter

from app.api.deps import CurrentUser, SessionDep
from app.schemas.dto import AuthResponse, LoginRequest, RegisterRequest, UserResponse
from app.services.auth_service import AuthService, to_user_response

router = APIRouter(prefix="/api/auth", tags=["Kimlik Doğrulama"])


@router.post("/register", response_model=AuthResponse, status_code=201)
def register(body: RegisterRequest, session: SessionDep):
    return AuthService(session).register(body.username, body.full_name, body.password)


@router.post("/login", response_model=AuthResponse)
def login(body: LoginRequest, session: SessionDep):
    return AuthService(session).login(body.username, body.password)


@router.get("/me", response_model=UserResponse)
def me(user: CurrentUser):
    return to_user_response(user)
