from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.repositories.auth_repository import AuthRepository
from app.schemas.auth import RegisterRequest, RegisterResponse
from app.services.auth_service import AuthService
from app.core.exceptions import (
    EmailAlreadyExistsError,
    UsernameAlreadyExistsError,
)
from fastapi import Response

from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
)
router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db),
):
    repository = AuthRepository(db)
    service = AuthService(repository)

    try:
        return service.register(request)

    except EmailAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already exists.",
        )

    except UsernameAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists.",
        )
    
@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
)
def login(
    request: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    repository = AuthRepository(db)
    service = AuthService(repository)

    login_response, refresh_token = service.login(request)

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,      # True in production (HTTPS)
        samesite="lax",
        max_age=60 * 60 * 24 * 7,
    )

    return login_response