from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.batch_schema import (
    BatchCreate,
    BatchUpdate,
    BatchResponse
)
from app.services.batch_service import (
    create_batch,
    get_all_batches,
    get_batch_by_id,
    update_batch,
    delete_batch
)

from app.models.user import User
from app.services.auth_service import get_current_active_user

router = APIRouter(
    prefix="/batches",
    tags=["batches"]
)


@router.post("/", response_model=BatchResponse)
def register_batch(
    batch: BatchCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return create_batch(
        db=db,
        batch=batch,
        current_user=current_user
    )


@router.get("/", response_model=list[BatchResponse])
def read_all_batches(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_all_batches(
        db=db,
        current_user=current_user
    )


@router.get("/{batch_id}", response_model=BatchResponse)
def read_batch(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_batch_by_id(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )


@router.put("/{batch_id}", response_model=BatchResponse)
def update_existing_batch(
    batch_id: int,
    batch: BatchUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return update_batch(
        db=db,
        batch_id=batch_id,
        batch_data=batch,
        current_user=current_user
    )

@router.delete("/{batch_id}")
def delete_existing_batch(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return delete_batch(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )