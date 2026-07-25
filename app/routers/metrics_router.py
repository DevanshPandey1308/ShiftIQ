from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.dependencies import get_db

from app.models.user import User
from app.services.auth_service import get_current_active_user

from app.schemas.metrics_schema import MetricsResponse
from app.services.metrics_service import get_metrics

router = APIRouter(
    prefix="/metrics",
    tags=["Metrics"]
)


@router.get(
    "/",
    response_model=MetricsResponse
)
def read_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_metrics(db=db)