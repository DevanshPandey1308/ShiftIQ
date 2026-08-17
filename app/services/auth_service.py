import secrets

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.jwt_handler import create_access_token, verify_access_token
from app.core.security import hash_api_key, hash_password, verify_password
from app.database.dependencies import get_db
from app.models.user import User
from app.models.api_key import APIKey
from app.schemas.auth_schema import UserRegister

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login",
    auto_error=False
)


def register_user(
    db: Session,
    user: UserRegister
):
    existing_username = (
        db.query(User)
        .filter(User.username == user.username)
        .first()
    )

    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists."
        )

    existing_email = (
        db.query(User)
        .filter(User.email == user.email)
        .first()
    )

    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists."
        )

    new_user = User(
        username=user.username,
        email=user.email,
        password_hash=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

def authenticate_user(
    db: Session,
    form_data: OAuth2PasswordRequestForm
):
    user = (
        db.query(User)
        .filter(User.email == form_data.username)
        .first()
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )

    if not verify_password(
        form_data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )

    access_token = create_access_token(
        data={
            "sub": user.email,
            "user_id": user.id,
            "username": user.username
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

def create_api_key(
    db: Session,
    current_user: User
) -> str:
    raw_key = secrets.token_urlsafe(32)
    db.add(APIKey(
        owner_id=current_user.id,
        key_hash=hash_api_key(raw_key)
    ))
    db.commit()
    return raw_key


def get_current_user(
    token: str | None = Depends(oauth2_scheme),
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
    db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    user = None

    if token:
        try:
            payload = verify_access_token(token)
            email = payload.get("sub")

            if email is None:
                raise credentials_exception

            user = (
                db.query(User)
                .filter(User.email == email)
                .first()
            )
        except JWTError:
            raise credentials_exception
    elif x_api_key:
        api_key = (
            db.query(APIKey)
            .filter(APIKey.key_hash == hash_api_key(x_api_key))
            .first()
        )
        if api_key:
            user = api_key.owner

    if user is None:
        raise credentials_exception

    return user

def get_current_active_user(
    current_user: User = Depends(get_current_user)
):
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user."
        )

    return current_user
