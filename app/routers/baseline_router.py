from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.dataset_schema import BaselineResponse
from app.services.auth_service import get_current_active_user
from app.services.baseline_service import (
    create_baseline,
    delete_baseline,
    get_baseline,
    get_baselines,
)


router = APIRouter(prefix="/baselines", tags=["Baselines"])


@router.post("/upload", response_model=BaselineResponse, status_code=201)
def upload_baseline(
    name: str = Form(...),
    file: UploadFile = File(...),
    model_id: int | None = Form(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return create_baseline(db, name, file, current_user, model_id)


@router.get("", response_model=list[BaselineResponse])
def list_baselines(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_baselines(db, current_user)


@router.get("/{baseline_id}", response_model=BaselineResponse)
def read_baseline(
    baseline_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_baseline(db, baseline_id, current_user)


@router.delete("/{baseline_id}")
def remove_baseline(
    baseline_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return delete_baseline(db, baseline_id, current_user)
