from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.database.dependencies import get_db

from app.models.user import User
from app.services.auth_service import get_current_active_user

from app.schemas.metrics_schema import MetricsResponse
from app.services.metrics_service import get_metrics
from app.services.prometheus_metrics import render_prometheus_metrics

router = APIRouter(
    prefix="/metrics",
    tags=["Metrics"]
)


@router.get("/prometheus", include_in_schema=True)
def read_prometheus_metrics():
    """Infrastructure scrape endpoint; the existing JSON endpoint stays authenticated."""
    content, media_type = render_prometheus_metrics()
    return Response(content=content, media_type=media_type)


@router.get(
    "/",
    response_model=MetricsResponse
)
def read_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_metrics(db=db)
