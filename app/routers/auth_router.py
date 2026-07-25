from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.auth_schema import (
    Token,
    UserRegister,
    UserResponse,
)
from app.services.auth_service import (
    authenticate_user,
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


@router.get(
    "/me",
    response_model=UserResponse
)
def read_current_user(
    current_user=Depends(get_current_active_user)
):
    return current_user