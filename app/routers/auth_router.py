from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.auth_schema import (
    Token,
    APIKeyResponse,
    UserRegister,
    UserResponse,
)
from app.services.auth_service import (
    authenticate_user,
    create_api_key,
    get_current_active_user,
    register_user,
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201
)
def register(
    user: UserRegister,
    db: Session = Depends(get_db)
):
    return register_user(
        db,
        user
    )


@router.post(
    "/login",
    response_model=Token
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    return authenticate_user(
        db,
        form_data
    )


@router.post(
    "/api-key",
    response_model=APIKeyResponse,
    status_code=201
)
def generate_api_key(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return {
        "api_key": create_api_key(
            db=db,
            current_user=current_user
        )
    }


@router.get(
    "/me",
    response_model=UserResponse
)
def read_current_user(
    current_user=Depends(get_current_active_user)
):
    return current_user
