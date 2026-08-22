from sqlalchemy.orm import Session
from fastapi import HTTPException
from fastapi.responses import Response

import csv
import io
import json

from app.models.batch import Batch
from app.models.dataset import Dataset
from app.models.drift_report import DriftReport
from app.models.user import User

from app.utils.feature_ranking import rank_features
from app.utils.tabular import json_safe


def _health_score_severity(health_score: float) -> str:
    if health_score >= 90:
        return "None"
    if health_score >= 70:
        return "Minor"
    if health_score >= 40:
        return "Moderate"
    return "Critical"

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

def _get_authorized_report(
    db: Session,
    report_id: int,
    current_user: User
) -> DriftReport:

    report = (
        db.query(DriftReport)
        .filter(DriftReport.id == report_id)
        .first()
    )

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Drift report not found."
        )

    batch = _get_authorized_batch(
        db=db,
        batch_id=report.batch_id,
        current_user=current_user
    )

    return report

def create_drift_report(
    db: Session,
    batch_id: int,
    psi_results: dict,
    ks_results: dict,
    chi_square_results: dict,
    js_results: dict,
    missing_value_drift: dict,
    health_score: float
):
    report = DriftReport(
        batch_id=batch_id,
        psi_results=json_safe(psi_results),
        ks_results=json_safe(ks_results),
        chi_square_results=json_safe(chi_square_results),
        js_results=json_safe(js_results),
        missing_value_drift=json_safe(missing_value_drift),
        health_score=health_score
    )

    db.add(report)
    db.commit()
    db.refresh(report)

    return report

def get_all_drift_reports(
    db: Session,
    current_user: User
):
    return (
        db.query(DriftReport)
        .join(Batch, DriftReport.batch_id == Batch.id)
        .join(Dataset, Batch.dataset_id == Dataset.id)
        .filter(
            Dataset.owner_id == current_user.id
        )
        .all()
    )

def get_drift_report_by_id(
    db: Session,
    report_id: int,
    current_user: User
):
    return _get_authorized_report(
        db=db,
        report_id=report_id,
        current_user=current_user
    )

def get_drift_report_by_batch(
    db: Session,
    batch_id: int,
    current_user: User
):
    _get_authorized_batch(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )

    report = (
        db.query(DriftReport)
        .filter(DriftReport.batch_id == batch_id)
        .first()
    )

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Drift Report not found."
        )

    return report

def get_feature_ranking_by_batch(
    db: Session,
    batch_id: int,
    current_user: User
):
    batch = _get_authorized_batch(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )

    report = (
        db.query(DriftReport)
        .filter(DriftReport.batch_id == batch_id)
        .first()
    )

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Drift Report not found."
        )

    return rank_features(
        psi_results=report.psi_results,
        ks_results=report.ks_results,
        js_results=report.js_results,
        chi_square_results=report.chi_square_results,
        missing_value_drift=report.missing_value_drift,
        baseline_profile=(batch.baseline_dataset.profile_data if batch.baseline_dataset else None),
        batch_profile=(batch.dataset.profile_data if batch.dataset else None),
    )

def compare_drift_reports(
    db: Session,
    batch_a: int,
    batch_b: int,
    current_user: User
):
    _get_authorized_batch(
        db=db,
        batch_id=batch_a,
        current_user=current_user
    )

    _get_authorized_batch(
        db=db,
        batch_id=batch_b,
        current_user=current_user
    )

    report_a = (
        db.query(DriftReport)
        .filter(DriftReport.batch_id == batch_a)
        .first()
    )

    report_b = (
        db.query(DriftReport)
        .filter(DriftReport.batch_id == batch_b)
        .first()
    )

    if not report_a or not report_b:
        raise HTTPException(
            status_code=404,
            detail="One or both drift reports not found."
        )

    health_difference = round(
        report_b.health_score - report_a.health_score,
        2
    )

    if health_difference > 0:
        trend = "Improved"
    elif health_difference < 0:
        trend = "Degraded"
    else:
        trend = "No Change"

    return {
        "batch_a_id": batch_a,
        "batch_b_id": batch_b,

        "health_score_a": report_a.health_score,
        "health_score_b": report_b.health_score,
        "health_score_change": health_difference,
        "health_trend": trend,
        "severity_a": _health_score_severity(report_a.health_score),
        "severity_b": _health_score_severity(report_b.health_score),

        "psi_comparison": {
            "batch_a": report_a.psi_results,
            "batch_b": report_b.psi_results
        },

        "ks_comparison": {
            "batch_a": report_a.ks_results,
            "batch_b": report_b.ks_results
        },

        "chi_square_comparison": {
            "batch_a": report_a.chi_square_results,
            "batch_b": report_b.chi_square_results
        },

        "js_comparison": {
            "batch_a": report_a.js_results,
            "batch_b": report_b.js_results
        },

        "missing_value_comparison": {
            "batch_a": report_a.missing_value_drift,
            "batch_b": report_b.missing_value_drift
        }
    }

def get_drift_report_summary(
    db: Session,
    batch_id: int,
    current_user: User
):
    batch = _get_authorized_batch(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )

    report = (
        db.query(DriftReport)
        .filter(DriftReport.batch_id == batch_id)
        .first()
    )

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Drift Report not found."
        )

    health_score = report.health_score

    severity = _health_score_severity(health_score)

    return {
        "batch_id": batch.id,
        "status": batch.status,
        "health_score": report.health_score,
        "severity": severity,
        "processing_started_at": batch.processing_started_at,
        "processing_completed_at": batch.processing_completed_at,
        "created_at": report.created_at
    }

def get_drift_history(
    db: Session,
    baseline_dataset_id: int,
    current_user: User
):
    baseline = (
        db.query(Dataset)
        .filter(Dataset.id == baseline_dataset_id)
        .first()
    )

    if not baseline:
        raise HTTPException(
            status_code=404,
            detail="Baseline dataset not found."
        )

    if baseline.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to access this baseline dataset."
        )

    if baseline.dataset_type != "BASELINE":
        raise HTTPException(
            status_code=400,
            detail="Provided dataset is not a baseline dataset."
        )

    batch_datasets = (
        db.query(Dataset)
        .filter(
            Dataset.owner_id == current_user.id,
            Dataset.dataset_type == "BATCH"
        )
        .order_by(Dataset.created_at.asc())
        .all()
    )

    history = []

    for dataset in batch_datasets:

        batch = next(
            (item for item in dataset.batches if item.baseline_dataset_id == baseline.id),
            None,
        )

        if not batch:
            continue

        if not batch.drift_report:
            continue

        report = batch.drift_report

        severity = _health_score_severity(report.health_score)

        history.append({
            "batch_id": batch.id,
            "dataset_name": dataset.name,
            "health_score": report.health_score,
            "severity": severity,
            "processed_at": batch.processing_completed_at,
            "created_at": report.created_at
        })

    return {
        "baseline_dataset_id": baseline.id,
        "model_id": baseline.model_id,
        "history": history
    }

def export_drift_report_json(
    db: Session,
    batch_id: int,
    current_user: User
):
    _get_authorized_batch(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )

    report = (
        db.query(DriftReport)
        .filter(DriftReport.batch_id == batch_id)
        .first()
    )

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Drift Report not found."
        )

    report_data = {
        "id": report.id,
        "batch_id": report.batch_id,
        "psi_results": json_safe(report.psi_results),
        "ks_results": json_safe(report.ks_results),
        "chi_square_results": json_safe(report.chi_square_results),
        "js_results": json_safe(report.js_results),
        "missing_value_drift": json_safe(report.missing_value_drift),
        "health_score": report.health_score,
        "created_at": report.created_at.isoformat()
    }

    json_content = json.dumps(
        report_data,
        indent=4,
        allow_nan=False,
    )

    return Response(
        content=json_content,
        media_type="application/json",
        headers={
            "Content-Disposition":
            f'attachment; filename="drift_report_batch_{batch_id}.json"'
        }
    )

def export_drift_report_csv(
    db: Session,
    batch_id: int,
    current_user: User
):
    _get_authorized_batch(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )

    report = (
        db.query(DriftReport)
        .filter(DriftReport.batch_id == batch_id)
        .first()
    )

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Drift Report not found."
        )

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Feature",
        "PSI",
        "PSI Status",
        "KS Statistic",
        "KS P-Value",
        "KS Drift",
        "Chi-Square",
        "Chi-Square P-Value",
        "Chi-Square Drift",
        "JS Divergence",
        "Baseline Missing %",
        "Batch Missing %",
        "Missing Difference %",
        "Missing Drift",
    ])

    psi_results = json_safe(report.psi_results or {})
    ks_results = json_safe(report.ks_results or {})
    chi_square_results = json_safe(report.chi_square_results or {})
    js_results = json_safe(report.js_results or {})
    missing_value_drift = json_safe(report.missing_value_drift or {})
    features = sorted(set(psi_results) | set(ks_results) | set(chi_square_results) | set(js_results) | set(missing_value_drift))

    for feature in features:

        psi = psi_results.get(feature, {})

        ks = ks_results.get(feature, {})

        chi_square = chi_square_results.get(feature, {})

        js = js_results.get(feature, {})

        missing = missing_value_drift.get(feature, {})

        writer.writerow([
            feature,
            psi.get("psi"),
            psi.get("status"),
            ks.get("ks_statistic"),
            ks.get("p_value"),
            ks.get("drift_detected"),
            chi_square.get("chi_square"),
            chi_square.get("p_value"),
            chi_square.get("drift_detected"),
            js.get("js_divergence"),
            missing.get("baseline_missing_percent"),
            missing.get("batch_missing_percent"),
            missing.get("difference_percent"),
            missing.get("status"),
        ])

    csv_content = output.getvalue()

    output.close()

    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={
            "Content-Disposition":
            f'attachment; filename="drift_report_batch_{batch_id}.csv"'
        }
    )
