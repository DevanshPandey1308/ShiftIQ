import pandas as pd
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.batch import Batch
from app.models.dataset import Dataset

from app.utils.profiler import (
    generate_dataset_profile,
    get_numeric_statistics,
    get_categorical_statistics
)

from app.utils.drift_engine import (
    prepare_dataset_comparison
)

from app.utils.ai_recommendation_engine import (
    generate_ai_insight
)

from app.services.drift_report_service import (
    create_drift_report
)

from app.services.alert_service import (
    create_alert
)

from app.services.ai_insight_service import (
    create_ai_insight
)

from app.services.webhook_sender import (
    send_webhook_notifications
)
from app.utils.feature_ranking import rank_features
from app.utils.tabular import json_safe


def get_overall_severity(health_score: float) -> str:
    if health_score >= 90:
        return "None"

    if health_score >= 70:
        return "Minor"

    if health_score >= 40:
        return "Moderate"

    return "Critical"


def process_dataset(
    db: Session,
    batch_id: int
):
    batch = db.query(Batch).filter(
        Batch.id == batch_id
    ).first()

    if not batch:
        raise ValueError("Batch not found.")

    dataset = db.query(Dataset).filter(
        Dataset.id == batch.dataset_id
    ).first()

    if not dataset:
        raise ValueError("Dataset not found.")

    try:
        batch.status = "Processing"
        batch.processing_started_at = datetime.utcnow()

        db.commit()

        from app.utils.tabular import read_tabular_file
        df = read_tabular_file(dataset.file_path)

        profile = generate_dataset_profile(df)

        profile["numeric_statistics"] = get_numeric_statistics(df)

        profile["categorical_statistics"] = get_categorical_statistics(df)

        if dataset.dataset_type == "BATCH":

            baseline_dataset = batch.baseline_dataset
            if baseline_dataset is None:
                baseline_dataset = db.query(Dataset).filter(
                    Dataset.model_id == dataset.model_id,
                    Dataset.dataset_type == "BASELINE"
                ).first()

            if not baseline_dataset:
                raise ValueError(
                    "Baseline dataset not found for this ML Model."
                )

            comparison = prepare_dataset_comparison(
                baseline_dataset.file_path,
                dataset.file_path
            )

            profile["drift_analysis"] = {
                "comparison": {
                    "numeric_columns": comparison["numeric_columns"],
                    "categorical_columns": comparison["categorical_columns"]
                },
                "psi_results": comparison["psi_results"],
                "ks_results": comparison["ks_results"],
                "chi_square_results": comparison["chi_square_results"],
                "js_results": comparison["js_results"],
                "missing_value_drift": comparison["missing_value_drift"],
                "health_score": comparison["health_score"]
            }

            create_drift_report(
                db=db,
                batch_id=batch.id,
                psi_results=comparison["psi_results"],
                ks_results=comparison["ks_results"],
                chi_square_results=comparison["chi_square_results"],
                js_results=comparison["js_results"],
                missing_value_drift=comparison["missing_value_drift"],
                health_score=comparison["health_score"]
            )

            health_score = comparison["health_score"]

            feature_ranking = rank_features(
                comparison["psi_results"],
                comparison["ks_results"],
                comparison["js_results"],
                comparison["chi_square_results"],
                comparison["missing_value_drift"],
                baseline_dataset.profile_data,
                profile,
            )

            batch.health_score = health_score

            severity = get_overall_severity(
                health_score
            )

            alerted_features = [
                feature for feature in feature_ranking
                if feature["severity"] in {"Moderate", "Critical"}
            ]
            for feature in alerted_features:
                create_alert(
                    db=db,
                    batch_id=batch.id,
                    severity=feature["severity"],
                    message=(
                        f"{feature['severity']} data drift detected for feature "
                        f"'{feature['feature']}'."
                    ),
                )

            ai_result = generate_ai_insight(
                health_score
            )

            create_ai_insight(
                db=db,
                batch_id=batch.id,
                insight=ai_result["insight"],
                recommendation=ai_result["recommendation"]
            )

        dataset.profile_data = json_safe(profile)
        batch.status = "done"
        batch.processing_completed_at = datetime.utcnow()

        db.commit()

        if dataset.dataset_type == "BATCH":

            payload = {
                "batch_id": batch.id,
                "dataset_id": dataset.id,
                "health_score": health_score,
                "status": batch.status,
                "severity": severity,
                "message": (
                    "Critical data drift detected."
                    if severity == "Critical"
                    else "Moderate data drift detected."
                    if severity == "Moderate"
                    else "Minor data drift detected."
                    if severity == "Minor"
                    else "No significant drift detected."
                ),
                "ai_insight": ai_result["insight"],
                "recommendation": ai_result["recommendation"],
                "timestamp": datetime.utcnow().isoformat()
            }

            if alerted_features:

                for feature in alerted_features:
                    feature_payload = payload | {
                        "feature": feature["feature"],
                        "feature_severity": feature["severity"],
                        "drift_scores": {
                            "psi": feature["psi"],
                            "ks_drift": feature["ks_drift"],
                            "chi_square": feature["chi_square"],
                            "chi_square_drift": feature["chi_square_drift"],
                            "js_divergence": feature["js_divergence"],
                            "missing_value_drift": feature["missing_value_drift"],
                        },
                    }
                    send_webhook_notifications(
                        db=db,
                        payload=feature_payload,
                        owner_id=dataset.owner_id
                    )

        return profile

    except Exception:
        db.rollback()

        batch.status = "failed"

        db.commit()

        raise
