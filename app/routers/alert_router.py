from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.dependencies import get_db

from app.models.user import User
from app.services.auth_service import get_current_active_user

from app.schemas.alert_schema import (
    AlertResponse
)

from app.services.alert_service import (
    get_all_alerts,
    get_alert_by_id,
    get_alerts_by_batch
)

router = APIRouter(
    prefix="/alerts",
    tags=["Alerts"]
)


@router.get(
    "/",
    response_model=list[AlertResponse]
)
def read_all_alerts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_all_alerts(
        db=db,
        current_user=current_user
    )


@router.get(
    "/{alert_id}",
    response_model=AlertResponse
)
def read_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_alert_by_id(
        db=db,
        alert_id=alert_id,
        current_user=current_user
    )


@router.get(
    "/batch/{batch_id}",
    response_model=list[AlertResponse]
)
def read_batch_alerts(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_alerts_by_batch(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )