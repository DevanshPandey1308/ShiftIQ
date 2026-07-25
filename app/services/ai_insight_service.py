from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.ai_insight import AIInsight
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


def _get_authorized_ai_insight(
    db: Session,
    insight_id: int,
    current_user: User
) -> AIInsight:

    ai_insight = (
        db.query(AIInsight)
        .filter(AIInsight.id == insight_id)
        .first()
    )

    if not ai_insight:
        raise HTTPException(
            status_code=404,
            detail="AI Insight not found."
        )

    _get_authorized_batch(
        db=db,
        batch_id=ai_insight.batch_id,
        current_user=current_user
    )

    return ai_insight


def create_ai_insight(
    db: Session,
    batch_id: int,
    insight: str,
    recommendation: str
):
    ai_insight = AIInsight(
        batch_id=batch_id,
        insight=insight,
        recommendation=recommendation
    )

    db.add(ai_insight)
    db.commit()
    db.refresh(ai_insight)

    return ai_insight


def get_all_ai_insights(
    db: Session,
    current_user: User
):
    return (
        db.query(AIInsight)
        .join(Batch)
        .join(Dataset)
        .filter(
            Dataset.owner_id == current_user.id
        )
        .all()
    )


def get_ai_insight_by_id(
    db: Session,
    insight_id: int,
    current_user: User
):
    return _get_authorized_ai_insight(
        db=db,
        insight_id=insight_id,
        current_user=current_user
    )


def get_ai_insights_by_batch(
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
        db.query(AIInsight)
        .filter(
            AIInsight.batch_id == batch_id
        )
        .all()
    )