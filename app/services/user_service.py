from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user_schema import UserUpdate


def _get_authorized_user(
    db: Session,
    user_id: int,
    current_user: User
) -> User:

    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found."
        )

    if user.id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to access this user."
        )

    return user


def get_all_users(
    db: Session,
    current_user: User
):
    return [current_user]


def get_user_by_id(
    db: Session,
    user_id: int,
    current_user: User
):
    return _get_authorized_user(
        db=db,
        user_id=user_id,
        current_user=current_user
    )


def update_user(
    db: Session,
    user_id: int,
    user_data: UserUpdate,
    current_user: User
):
    user = _get_authorized_user(
        db=db,
        user_id=user_id,
        current_user=current_user
    )

    user.username = user_data.username
    user.email = user_data.email

    db.commit()
    db.refresh(user)

    return user


def delete_user(
    db: Session,
    user_id: int,
    current_user: User
):
    user = _get_authorized_user(
        db=db,
        user_id=user_id,
        current_user=current_user
    )

    db.delete(user)
    db.commit()

    return {
        "message": "User deleted successfully."
    }