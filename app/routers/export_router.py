from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.user import User
from app.services.auth_service import get_current_active_user
from app.services.drift_report_service import (
    export_drift_report_csv,
    export_drift_report_json,
)


router = APIRouter(prefix="/export", tags=["Exports"])


@router.get("/{batch_id}/json")
def export_json(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return export_drift_report_json(db, batch_id, current_user)


@router.get("/{batch_id}/csv")
def export_csv(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return export_drift_report_csv(db, batch_id, current_user)
