from fastapi import APIRouter, status

from app.models.schemas import (
    UserRegister,
    UserLogin,
    AuthResponse,
    SignupResponse,
    PasswordResetRequest,
)
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=SignupResponse, status_code=status.HTTP_201_CREATED)
def register(user: UserRegister):
    """Register a new user and return a pending approval response."""
    return auth_service.register_user(**user.model_dump())


@router.post("/login", response_model=AuthResponse)
def login(user: UserLogin):
    """Authenticate user and return auth details."""
    return auth_service.login_user(user.user_name, user.user_password)


@router.post("/reset-password")
def reset_password(data: PasswordResetRequest):
    """Reset password by verifying phone and email."""
    return auth_service.reset_password(
        user_name=data.user_name,
        phone_no=data.phone_no,
        email_id=data.email_id,
        new_password=data.new_password,
    )
