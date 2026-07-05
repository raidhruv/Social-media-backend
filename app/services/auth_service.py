from app.core.security import hash_password
from app.models.user import User
from app.repositories.auth_repository import AuthRepository
from app.schemas.auth import RegisterRequest, RegisterResponse
from app.core.exceptions import (
    EmailAlreadyExistsError,
    UsernameAlreadyExistsError,
)
from app.core.jwt import (
    create_access_token,
    create_refresh_token,
)
from app.core.security import verify_password
from fastapi import HTTPException, status
from app.schemas.auth import LoginRequest, LoginResponse
import logging

logger = logging.getLogger(__name__)

class AuthService:
    def __init__(self, repository: AuthRepository):
        self.repository = repository

    def register(self, request: RegisterRequest) -> RegisterResponse:

        if self.repository.get_by_email(request.email):
            raise EmailAlreadyExistsError()

        if self.repository.get_by_username(request.username):
            raise UsernameAlreadyExistsError()

        logger.info(
            "Creating account for username='%s'",
            request.username,
        )

        user = User(
            first_name=request.first_name,
            last_name=request.last_name,
            username=request.username,
            email=request.email,
            hashed_password=hash_password(request.password),
        )

        self.repository.create(user)

        logger.info(
            "Account created successfully for username='%s'",
            request.username,
        )

        return RegisterResponse(
            message="Registration successful. Please verify your email."
        )
    
    def login(
        self,
        request: LoginRequest,
    ):
        user = self.repository.get_by_email(request.email)

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

        if not verify_password(
            request.password,
            user.hashed_password,
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

        access_token = create_access_token(
            str(user.id),
        )

        refresh_token = create_refresh_token(
            str(user.id),
        )

        return LoginResponse(
            access_token=access_token,
            token_type="Bearer",
        ), refresh_token