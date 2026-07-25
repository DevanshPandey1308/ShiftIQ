from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, UploadFile, File, Form

from app.database.dependencies import get_db
from app.schemas.dataset_schema import (
    DatasetCreate,
    DatasetUpdate,
    DatasetResponse,
)
from app.services.dataset_service import (
    create_dataset,
    get_all_datasets,
    get_dataset_by_id,
    update_dataset,
    delete_dataset,
    get_dataset_profile
)

from app.services.auth_service import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/datasets", tags=["datasets"])


@router.post("/", response_model=DatasetResponse)
def register_dataset(
    name: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return create_dataset(
        db=db,
        name=name,
        file=file,
        current_user=current_user
    )

@router.get("/", response_model=list[DatasetResponse])
def read_all_datasets(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_all_datasets(
        db=db,
        current_user=current_user
    )


@router.get("/{dataset_id}", response_model=DatasetResponse)
def read_dataset(
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_dataset_by_id(
        db=db,
        dataset_id=dataset_id,
        current_user=current_user
    )

@router.get("/{dataset_id}/profile")
def read_dataset_profile(
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_dataset_profile(
        db=db,
        dataset_id=dataset_id,
        current_user=current_user
    )


@router.put("/{dataset_id}", response_model=DatasetResponse)
def update_existing_dataset(
    dataset_id: int,
    dataset: DatasetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return update_dataset(
        db=db,
        dataset_id=dataset_id,
        dataset_data=dataset,
        current_user=current_user
    )


@router.delete("/{dataset_id}")
def delete_existing_dataset(
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return delete_dataset(
        db=db,
        dataset_id=dataset_id,
        current_user=current_user
    )