from app.core.security import hash_password
from app.models.user import User
from app.repositories.auth_repository import AuthRepository
from app.schemas.auth import RegisterRequest, RegisterResponse


class AuthService:
    def __init__(self, repository: AuthRepository):
        self.repository = repository

    def register(self, request: RegisterRequest) -> RegisterResponse:

        if self.repository.get_by_email(request.email):
            raise ValueError("Email already exists.")

        if self.repository.get_by_username(request.username):
            raise ValueError("Username already exists.")

        user = User(
            first_name=request.first_name,
            last_name=request.last_name,
            username=request.username,
            email=request.email,
            hashed_password=hash_password(request.password),
        )

        self.repository.create(user)

        return RegisterResponse(
            message="Registration successful. Please verify your email."
        )