from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Integer,
    String,
)
from sqlalchemy.orm import relationship

from app.database.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    username = Column(
        String,
        unique=True,
        nullable=False
    )

    email = Column(
        String,
        unique=True,
        nullable=False
    )

    password_hash = Column(
        String,
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    ml_models = relationship(
        "MLModel",
        back_populates="owner"
    )

    datasets = relationship(
        "Dataset",
        back_populates="owner"
    )

    webhooks = relationship(
    "Webhook",
    back_populates="owner",
    cascade="all, delete-orphan"
    )

    api_keys = relationship(
        "APIKey",
        back_populates="owner",
        cascade="all, delete-orphan"
    )
