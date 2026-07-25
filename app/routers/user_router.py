from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.dependencies import get_db

from app.models.user import User
from app.services.auth_service import get_current_active_user

from app.schemas.user_schema import UserResponse, UserUpdate

from app.services.user_service import (
    delete_user,
    get_all_users,
    get_user_by_id,
    update_user,
)

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.get(
    "/",
    response_model=list[UserResponse]
)
def read_all_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_all_users(
        db=db,
        current_user=current_user
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse
)
def read_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_user_by_id(
        db=db,
        user_id=user_id,
        current_user=current_user
    )


@router.put(
    "/{user_id}",
    response_model=UserResponse
)
def update_existing_user(
    user_id: int,
    user: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return update_user(
        db=db,
        user_id=user_id,
        user_data=user,
        current_user=current_user
    )


@router.delete(
    "/{user_id}"
)
def delete_existing_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return delete_user(
        db=db,
        user_id=user_id,
        current_user=current_user
    )