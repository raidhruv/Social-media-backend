from app.core.security import hash_password
from app.models.user import User
from app.repositories.auth_repository import AuthRepository
from app.schemas.auth import RegisterRequest, RegisterResponse
from app.core.exceptions import (
    EmailAlreadyExistsError,
    UsernameAlreadyExistsError,
)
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