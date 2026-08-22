from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.ml_model import MLModel
from app.models.dataset import Dataset
from app.models.batch import Batch
from app.models.alert import Alert

from app.models.ai_insight import AIInsight
from app.models.user import User


def _get_user_model_ids(
    db: Session,
    current_user: User
):
    return [
        model.id
        for model in (
            db.query(MLModel)
            .filter(
                MLModel.owner_id == current_user.id
            )
            .all()
        )
    ]

def get_dashboard_summary(
    db: Session,
    current_user: User
):
    model_ids = _get_user_model_ids(
        db=db,
        current_user=current_user
    )

    total_models = len(model_ids)

    total_datasets = (
        db.query(Dataset)
        .filter(
            Dataset.model_id.in_(model_ids)
        )
        .count()
    )

    dataset_ids = [
        dataset.id
        for dataset in (
            db.query(Dataset)
            .filter(
                Dataset.model_id.in_(model_ids)
            )
            .all()
        )
    ]

    batch_ids = [
        batch.id
        for batch in (
            db.query(Batch)
            .filter(
                Batch.dataset_id.in_(dataset_ids)
            )
            .all()
        )
    ]

    total_batches = (
        db.query(Batch)
        .filter(
            Batch.dataset_id.in_(dataset_ids)
        )
        .count()
    )

    completed_batches = (
        db.query(Batch)
        .filter(
            Batch.dataset_id.in_(dataset_ids),
            Batch.status == "Completed"
        )
        .count()
    )

    failed_batches = (
        db.query(Batch)
        .filter(
            Batch.dataset_id.in_(dataset_ids),
            Batch.status == "Failed"
        )
        .count()
    )

    active_alerts = (
        db.query(Alert)
        .filter(
            Alert.batch_id.in_(batch_ids),
            Alert.is_resolved.is_(False)
        )
        .count()
    )

    average_health_score = (
        db.query(
            func.avg(Batch.health_score)
        )
        .filter(
            Batch.dataset_id.in_(dataset_ids)
        )
        .scalar()
    )

    latest_batch = (
        db.query(Batch)
        .filter(
            Batch.dataset_id.in_(dataset_ids)
        )
        .order_by(
            Batch.id.desc()
        )
        .first()
    )

    if average_health_score is not None:
        average_health_score = round(
            float(average_health_score),
            2
        )

    return {
        "total_models": total_models,
        "total_datasets": total_datasets,
        "total_batches": total_batches,
        "completed_batches": completed_batches,
        "failed_batches": failed_batches,
        "active_alerts": active_alerts,
        "average_health_score": average_health_score,
        "latest_batch": latest_batch
    }


def get_recent_batches(
    db: Session,
    current_user: User,
    limit: int = 10
):
    model_ids = _get_user_model_ids(
        db=db,
        current_user=current_user
    )

    dataset_ids = [
        dataset.id
        for dataset in (
            db.query(Dataset)
            .filter(
                Dataset.model_id.in_(model_ids)
            )
            .all()
        )
    ]

    return (
        db.query(Batch)
        .filter(
            Batch.dataset_id.in_(dataset_ids)
        )
        .order_by(
            Batch.id.desc()
        )
        .limit(limit)
        .all()
    )


def get_health_trend(
    db: Session,
    current_user: User,
    limit: int = 10
):
    model_ids = _get_user_model_ids(
        db=db,
        current_user=current_user
    )

    dataset_ids = [
        dataset.id
        for dataset in (
            db.query(Dataset)
            .filter(
                Dataset.model_id.in_(model_ids)
            )
            .all()
        )
    ]

    batches = (
        db.query(Batch)
        .filter(
            Batch.dataset_id.in_(dataset_ids),
            Batch.health_score.is_not(None)
        )
        .order_by(
            Batch.processing_completed_at.desc()
        )
        .limit(limit)
        .all()
    )

    batches.reverse()

    return [
        {
            "batch_id": batch.id,
            "health_score": batch.health_score,
            "processing_completed_at": batch.processing_completed_at
        }
        for batch in batches
    ]


def get_alert_analytics(
    db: Session,
    current_user: User
):
    model_ids = _get_user_model_ids(
        db=db,
        current_user=current_user
    )

    dataset_ids = [
        dataset.id
        for dataset in (
            db.query(Dataset)
            .filter(
                Dataset.model_id.in_(model_ids)
            )
            .all()
        )
    ]

    batch_ids = [
        batch.id
        for batch in (
            db.query(Batch)
            .filter(
                Batch.dataset_id.in_(dataset_ids)
            )
            .all()
        )
    ]

    total_alerts = (
        db.query(Alert)
        .filter(
            Alert.batch_id.in_(batch_ids)
        )
        .count()
    )

    high_alerts = (
        db.query(Alert)
        .filter(
            Alert.batch_id.in_(batch_ids),
            Alert.severity.in_(["Critical", "HIGH"])
        )
        .count()
    )

    medium_alerts = (
        db.query(Alert)
        .filter(
            Alert.batch_id.in_(batch_ids),
            Alert.severity.in_(["Moderate", "MEDIUM"])
        )
        .count()
    )

    low_alerts = (
        db.query(Alert)
        .filter(
            Alert.batch_id.in_(batch_ids),
            Alert.severity.in_(["Minor", "LOW"])
        )
        .count()
    )

    return {
        "total_alerts": total_alerts,
        "high_alerts": high_alerts,
        "medium_alerts": medium_alerts,
        "low_alerts": low_alerts
    }
    

def get_model_analytics(
    db: Session,
    current_user: User
):
    models = (
        db.query(MLModel)
        .filter(
            MLModel.owner_id == current_user.id
        )
        .all()
    )

    result = []

    for model in models:

        datasets = (
            db.query(Dataset)
            .filter(
                Dataset.model_id == model.id
            )
            .all()
        )

        dataset_ids = [
            dataset.id
            for dataset in datasets
        ]

        batches = (
            db.query(Batch)
            .filter(
                Batch.dataset_id.in_(dataset_ids)
            )
            .all()
        )

        total_batches = len(batches)

        health_scores = [
            batch.health_score
            for batch in batches
            if batch.health_score is not None
        ]

        average_health = (
            round(
                sum(health_scores) / len(health_scores),
                2
            )
            if health_scores
            else None
        )

        latest_batch = (
            max(
                batches,
                key=lambda batch: batch.id
            )
            if batches
            else None
        )

        result.append({
            "model_id": model.id,
            "model_name": model.name,
            "total_batches": total_batches,
            "average_health_score": average_health,
            "latest_batch_status": (
                latest_batch.status
                if latest_batch
                else None
            )
        })

    return result


def get_recent_activity(
    db: Session,
    current_user: User,
    limit: int = 10
):
    model_ids = _get_user_model_ids(
        db=db,
        current_user=current_user
    )

    dataset_ids = [
        dataset.id
        for dataset in (
            db.query(Dataset)
            .filter(
                Dataset.model_id.in_(model_ids)
            )
            .all()
        )
    ]

    batch_ids = [
        batch.id
        for batch in (
            db.query(Batch)
            .filter(
                Batch.dataset_id.in_(dataset_ids)
            )
            .all()
        )
    ]

    activities = []

    # Recent batches
    batches = (
        db.query(Batch)
        .filter(
            Batch.dataset_id.in_(dataset_ids),
            Batch.processing_completed_at.is_not(None)
        )
        .order_by(
            Batch.processing_completed_at.desc()
        )
        .limit(limit)
        .all()
    )

    for batch in batches:
        activities.append({
            "activity_type": "Batch",
            "title": f"Batch #{batch.id} completed ({batch.status})",
            "timestamp": batch.processing_completed_at
        })

    # Recent alerts
    alerts = (
        db.query(Alert)
        .filter(
            Alert.batch_id.in_(batch_ids)
        )
        .order_by(
            Alert.created_at.desc()
        )
        .limit(limit)
        .all()
    )

    for alert in alerts:
        activities.append({
            "activity_type": "Alert",
            "title": f"{alert.severity} alert generated",
            "timestamp": alert.created_at
        })

    # Recent AI insights
    insights = (
        db.query(AIInsight)
        .filter(
            AIInsight.batch_id.in_(batch_ids)
        )
        .order_by(
            AIInsight.created_at.desc()
        )
        .limit(limit)
        .all()
    )

    for insight in insights:
        activities.append({
            "activity_type": "AI Insight",
            "title": insight.insight,
            "timestamp": insight.created_at
        })

    activities.sort(
        key=lambda activity: activity["timestamp"],
        reverse=True
    )

    return activities[:limit]
