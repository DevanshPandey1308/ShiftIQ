from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.batch import Batch
from app.models.dataset import Dataset
from app.models.user import User


def _get_authorized_batch(
    db: Session,
    batch_id: int,
    current_user: User
) -> Batch:

    batch = (
        db.query(Batch)
        .filter(Batch.id == batch_id)
        .first()
    )

    if not batch:
        raise HTTPException(
            status_code=404,
            detail="Batch not found."
        )

    dataset = (
        db.query(Dataset)
        .filter(Dataset.id == batch.dataset_id)
        .first()
    )

    if not dataset:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    if dataset.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to access this batch."
        )

    return batch


def _get_authorized_alert(
    db: Session,
    alert_id: int,
    current_user: User
) -> Alert:

    alert = (
        db.query(Alert)
        .filter(Alert.id == alert_id)
        .first()
    )

    if not alert:
        raise HTTPException(
            status_code=404,
            detail="Alert not found."
        )

    _get_authorized_batch(
        db=db,
        batch_id=alert.batch_id,
        current_user=current_user
    )

    return alert


def create_alert(
    db: Session,
    batch_id: int,
    severity: str,
    message: str
):
    alert = Alert(
        batch_id=batch_id,
        severity=severity,
        message=message
    )

    db.add(alert)
    db.commit()
    db.refresh(alert)

    return alert


def get_all_alerts(
    db: Session,
    current_user: User
):
    return (
        db.query(Alert)
        .join(Batch, Alert.batch_id == Batch.id)
        .join(Dataset, Batch.dataset_id == Dataset.id)
        .filter(
            Dataset.owner_id == current_user.id
        )
        .order_by(
            Alert.created_at.desc()
        )
        .all()
    )

def get_alert_by_id(
    db: Session,
    alert_id: int,
    current_user: User
):
    return _get_authorized_alert(
        db=db,
        alert_id=alert_id,
        current_user=current_user
    )


def get_alerts_by_batch(
    db: Session,
    batch_id: int,
    current_user: User
):
    _get_authorized_batch(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )

    return (
        db.query(Alert)
        .filter(
            Alert.batch_id == batch_id
        )
        .all()
    )
