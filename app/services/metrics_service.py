from sqlalchemy.orm import Session

from app.models.user import User
from app.models.ml_model import MLModel
from app.models.dataset import Dataset
from app.models.batch import Batch
from app.models.drift_report import DriftReport
from app.models.alert import Alert
from app.models.ai_insight import AIInsight
from app.models.webhook import Webhook


def get_metrics(db: Session):
    return {
        "total_users": db.query(User).count(),
        "total_models": db.query(MLModel).count(),
        "total_baseline_datasets": db.query(Dataset).filter(
            Dataset.dataset_type == "BASELINE"
        ).count(),
        "total_batch_datasets": db.query(Dataset).filter(
            Dataset.dataset_type == "BATCH"
        ).count(),
        "total_batches": db.query(Batch).count(),
        "total_drift_reports": db.query(DriftReport).count(),
        "total_alerts": db.query(Alert).count(),
        "total_ai_insights": db.query(AIInsight).count(),
        "total_webhooks": db.query(Webhook).count(),
    }