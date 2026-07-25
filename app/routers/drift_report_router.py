from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.dependencies import get_db

from app.schemas.drift_report_schema import (
    DriftReportResponse,
    FeatureRankingResponse,
    BatchComparisonResponse,
    DriftReportSummaryResponse,
    DriftHistoryResponse
)

from app.services.drift_report_service import (
    get_all_drift_reports,
    get_drift_report_by_id,
    get_drift_report_by_batch,
    get_feature_ranking_by_batch,
    compare_drift_reports,
    get_drift_report_summary,
    get_drift_history,
    export_drift_report_json,
    export_drift_report_csv
)

from app.models.user import User
from app.services.auth_service import get_current_active_user


router = APIRouter(
    prefix="/drift-reports",
    tags=["Drift Reports"]
)


@router.get(
    "/",
    response_model=list[DriftReportResponse]
)
def read_all_drift_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_all_drift_reports(
        db=db,
        current_user=current_user
    )


@router.get(
    "/compare",
    response_model=BatchComparisonResponse
)
def compare_reports(
    batch_a: int,
    batch_b: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return compare_drift_reports(
        db=db,
        batch_a=batch_a,
        batch_b=batch_b,
        current_user=current_user
    )


@router.get(
    "/batch/{batch_id}",
    response_model=DriftReportResponse
)
def read_batch_drift_report(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_drift_report_by_batch(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )


@router.get(
    "/batch/{batch_id}/features",
    response_model=list[FeatureRankingResponse]
)
def read_feature_ranking(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_feature_ranking_by_batch(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )


@router.get(
    "/batch/{batch_id}/summary",
    response_model=DriftReportSummaryResponse
)
def read_drift_report_summary(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_drift_report_summary(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )


@router.get(
    "/history/{baseline_dataset_id}",
    response_model=DriftHistoryResponse
)
def read_drift_history(
    baseline_dataset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_drift_history(
        db=db,
        baseline_dataset_id=baseline_dataset_id,
        current_user=current_user
    )


@router.get(
    "/batch/{batch_id}/export/json"
)
def export_json(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return export_drift_report_json(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )


@router.get(
    "/batch/{batch_id}/export/csv"
)
def export_csv(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return export_drift_report_csv(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )


@router.get(
    "/{report_id}",
    response_model=DriftReportResponse
)
def read_drift_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_drift_report_by_id(
        db=db,
        report_id=report_id,
        current_user=current_user
    )