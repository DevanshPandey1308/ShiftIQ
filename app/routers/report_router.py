from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.ai_insight_schema import AIReportResponse
from app.services.ai_insight_service import generate_ai_drift_report
from app.services.auth_service import get_current_active_user
from app.schemas.drift_report_schema import (
    BatchComparisonResponse,
    DriftHistoryResponse,
    DriftReportResponse,
    DriftReportSummaryResponse,
    FeatureRankingResponse,
)
from app.services.drift_report_service import (
    compare_drift_reports,
    get_drift_history,
    get_drift_report_by_batch,
    get_drift_report_summary,
    get_feature_ranking_by_batch,
)


router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/compare", response_model=BatchComparisonResponse)
def compare_reports(
    a: int,
    b: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return compare_drift_reports(db, a, b, current_user)


@router.get("/history/{baseline_id}", response_model=DriftHistoryResponse)
def read_report_history(
    baseline_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return get_drift_history(db, baseline_id, current_user)


@router.get("/{batch_id}/features", response_model=list[FeatureRankingResponse])
def read_report_features(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return get_feature_ranking_by_batch(db, batch_id, current_user)


@router.get("/{batch_id}/summary", response_model=DriftReportSummaryResponse)
def read_report_summary(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return get_drift_report_summary(db, batch_id, current_user)


@router.get("/{batch_id}/ai", response_model=AIReportResponse)
def read_ai_report(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return generate_ai_drift_report(db, batch_id, current_user)


@router.get("/{batch_id}", response_model=DriftReportResponse)
def read_report(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return get_drift_report_by_batch(db, batch_id, current_user)
