from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.batch_schema import (
    BatchCreate,
    BatchUpdate,
    BatchResponse,
    BatchStatusResponse,
    BatchUploadResponse
)
from app.services.batch_service import (
    create_batch,
    get_all_batches,
    get_batch_by_id,
    update_batch,
    delete_batch,
    get_batch_status,
    upload_batch
)

from app.models.user import User
from app.services.auth_service import get_current_active_user

router = APIRouter(
    prefix="/batches",
    tags=["batches"]
)


@router.post("/upload", response_model=BatchUploadResponse, status_code=202)
def upload_new_batch(
    baseline_id: int = Form(...),
    name: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return upload_batch(db, baseline_id, name, file, current_user)


@router.get("/{batch_id}/status", response_model=BatchStatusResponse)
def read_batch_status(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_batch_status(db, batch_id, current_user)


@router.post("", response_model=BatchResponse)
@router.post("/", response_model=BatchResponse, include_in_schema=False)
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


@router.get("", response_model=list[BatchResponse])
@router.get("/", response_model=list[BatchResponse], include_in_schema=False)
def read_all_batches(
    baseline_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    batches = get_all_batches(
        db=db,
        current_user=current_user
    )
    if baseline_id is not None:
        return [batch for batch in batches if batch.baseline_dataset_id == baseline_id]
    return batches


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
