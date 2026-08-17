from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.ai_insight_schema import AIReportResponse
from app.services.ai_insight_service import generate_ai_drift_report
from app.services.auth_service import get_current_active_user


router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/{batch_id}/ai", response_model=AIReportResponse)
def read_ai_report(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return generate_ai_drift_report(db, batch_id, current_user)
