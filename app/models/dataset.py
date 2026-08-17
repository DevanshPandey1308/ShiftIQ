from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    JSON
)
from sqlalchemy.orm import relationship

from app.database.database import Base


class Dataset(Base):
    __tablename__ = "datasets"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String,
        nullable=False
    )

    file_path = Column(
        String,
        nullable=False
    )

    # Owner of the dataset
    # (Will later come from JWT authentication)
    owner_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # ML Model this dataset belongs to
    model_id = Column(
        Integer,
        ForeignKey("ml_models.id"),
        nullable=True
    )

    # BASELINE or BATCH
    dataset_type = Column(
        String,
        nullable=True
    )

    # Metadata generated after processing
    row_count = Column(
        Integer,
        nullable=True
    )

    column_count = Column(
        Integer,
        nullable=True
    )

    profile_data = Column(
        JSON,
        nullable=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )


    owner = relationship(
        "User",
        back_populates="datasets"
    )

    model = relationship(
        "MLModel",
        back_populates="datasets"
    )

    batches = relationship(
        "Batch",
        foreign_keys="Batch.dataset_id",
        back_populates="dataset",
        cascade="all, delete-orphan"
    )

    baseline_for_batches = relationship(
        "Batch",
        foreign_keys="Batch.baseline_dataset_id",
        back_populates="baseline_dataset"
    )
