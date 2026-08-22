import csv
import json
import math
import unittest
from datetime import datetime
from types import SimpleNamespace

import numpy as np
import pandas as pd
from fastapi import HTTPException

from app.models.batch import Batch
from app.models.dataset import Dataset
from app.models.drift_report import DriftReport
from app.services.drift_report_service import (
    create_drift_report,
    export_drift_report_csv,
    export_drift_report_json,
    get_drift_report_summary,
)
from app.utils.drift_metrics import (
    calculate_chi_square,
    calculate_health_score,
    calculate_js_divergence,
    calculate_ks_test,
    calculate_psi,
)
from app.utils.missing_value_drift import calculate_missing_value_drift
from app.utils.profiler import get_numeric_statistics
from app.utils.feature_ranking import rank_features


class _Query:
    def __init__(self, value):
        self.value = value

    def filter(self, *args):
        return self

    def first(self):
        return self.value


class _ReportSession:
    def __init__(self, records=None):
        self.records = records or {}
        self.added = []

    def query(self, model):
        return _Query(self.records[model])

    def add(self, value):
        self.added.append(value)

    def commit(self):
        pass

    def refresh(self, value):
        pass


class DriftEngineTests(unittest.TestCase):
    def setUp(self):
        self.baseline = pd.DataFrame({
            "amount": [10.0, 11.0, 12.0, np.inf, np.nan],
            "country": ["IN", "IN", "US", None, "US"],
        })
        self.batch = pd.DataFrame({
            "amount": [30.0, 31.0, 32.0, -np.inf, np.nan],
            "country": ["IN", "DE", "DE", "DE", "DE"],
        })

    def test_numeric_drift_ignores_non_finite_values_and_stays_json_safe(self):
        psi = calculate_psi(self.baseline, self.batch, ["amount"])
        ks = calculate_ks_test(self.baseline, self.batch, ["amount"])
        js = calculate_js_divergence(self.baseline, self.batch, ["amount"])

        json.dumps({"psi": psi, "ks": ks, "js": js}, allow_nan=False)
        self.assertGreater(psi["amount"]["psi"], 0)
        self.assertEqual(ks["amount"]["ks_statistic"], 1.0)
        self.assertGreater(js["amount"]["js_divergence"], 0)

    def test_categorical_and_missing_value_drift_are_calculated(self):
        chi_square = calculate_chi_square(self.baseline, self.batch, ["country"])
        js = calculate_js_divergence(self.baseline, self.batch, [], ["country"])
        missing = calculate_missing_value_drift(self.baseline, self.batch)

        self.assertIn("country", chi_square)
        self.assertIn("drift_detected", chi_square["country"])
        self.assertIn("country", js)
        self.assertTrue(math.isfinite(js["country"]["js_divergence"]))
        self.assertGreater(js["country"]["js_divergence"], 0)
        self.assertEqual(missing["country"]["difference_percent"], 20.0)
        self.assertEqual(missing["country"]["status"], "Moderate")

    def test_empty_or_all_null_numeric_columns_return_safe_no_drift_results(self):
        baseline = pd.DataFrame({"amount": [np.nan, np.inf]})
        batch = pd.DataFrame({"amount": [np.nan, -np.inf]})

        self.assertEqual(calculate_psi(baseline, batch, ["amount"])["amount"]["psi"], 0.0)
        self.assertEqual(calculate_ks_test(baseline, batch, ["amount"])["amount"]["p_value"], 1.0)
        self.assertEqual(calculate_js_divergence(baseline, batch, ["amount"])["amount"]["js_divergence"], 0.0)
        self.assertEqual(get_numeric_statistics(baseline)["amount"]["mean"], None)

    def test_js_uses_normalized_numeric_probability_vectors(self):
        baseline = pd.DataFrame({"amount": [0.0] * 9 + [1.0]})
        batch = pd.DataFrame({"amount": [0.0, 1.0]})
        captured = {}

        from unittest.mock import patch
        with patch("app.utils.drift_metrics.jensenshannon", side_effect=lambda left, right: captured.update(left=left, right=right) or 0.0):
            calculate_js_divergence(baseline, batch, ["amount"])

        self.assertAlmostEqual(float(captured["left"].sum()), 1.0)
        self.assertAlmostEqual(float(captured["right"].sum()), 1.0)

    def test_feature_ranking_includes_categorical_features_and_chi_square_severity(self):
        ranking = rank_features(
            psi_results={"amount": {"psi": 0.0}},
            ks_results={"amount": {"drift_detected": False}},
            js_results={"amount": {"js_divergence": 0.0}, "country": {"js_divergence": 0.0}, "stable_country": {"js_divergence": 0.0}},
            chi_square_results={
                "country": {"drift_detected": True},
                "stable_country": {"drift_detected": False},
            },
            missing_value_drift={"country": {"status": "Moderate"}},
            baseline_profile={"categorical_statistics": {"country": {"distribution": {"IN": 2}}}},
            batch_profile={"categorical_statistics": {"country": {"distribution": {"DE": 2}}}},
        )
        by_feature = {item["feature"]: item for item in ranking}

        self.assertIn("amount", by_feature)
        self.assertIn("country", by_feature)
        self.assertEqual(by_feature["country"]["severity"], "Minor")
        self.assertEqual(by_feature["stable_country"]["severity"], "None")
        self.assertEqual(by_feature["country"]["missing_value_drift"]["status"], "Moderate")
        self.assertEqual(by_feature["country"]["baseline_statistics"]["distribution"], {"IN": 2})

    def test_profiles_include_numeric_and_categorical_distributions(self):
        from app.utils.profiler import get_categorical_statistics

        numeric = get_numeric_statistics(pd.DataFrame({"amount": [1.0, 2.0, 3.0]}))
        categorical = get_categorical_statistics(pd.DataFrame({"country": ["IN", "IN", "US"]}))

        self.assertEqual(sum(numeric["amount"]["distribution"]["counts"]), 3)
        self.assertEqual(categorical["country"]["distribution"], {"IN": 2, "US": 1})

    def test_csv_export_includes_categorical_only_metric_features(self):
        batch = SimpleNamespace(id=7, dataset_id=4)
        dataset = SimpleNamespace(owner_id=3)
        persisted = SimpleNamespace(
            id=11, batch_id=7,
            psi_results={"amount": {"psi": 0.2, "status": "Minor Drift"}},
            ks_results={"amount": {"ks_statistic": 0.2, "p_value": 0.1, "drift_detected": False}},
            chi_square_results={"country": {"chi_square": 20.0, "p_value": 0.01, "drift_detected": True}},
            js_results={"country": {"js_divergence": 0.3}},
            missing_value_drift={"country": {"baseline_missing_percent": 0.0, "batch_missing_percent": 10.0, "difference_percent": 10.0, "status": "Minor"}},
        )
        db = _ReportSession({Batch: batch, Dataset: dataset, DriftReport: persisted})

        rows = list(csv.reader(export_drift_report_csv(db, 7, SimpleNamespace(id=3)).body.decode().splitlines()))
        headers = rows[0]
        country = next(row for row in rows[1:] if row[0] == "country")

        self.assertIn("Chi-Square", headers)
        self.assertEqual(country[headers.index("Chi-Square")], "20.0")

    def test_report_summary_uses_blueprint_severity_labels(self):
        batch = SimpleNamespace(id=7, dataset_id=4, status="done", processing_started_at=None, processing_completed_at=None)
        dataset = SimpleNamespace(owner_id=3)
        report = SimpleNamespace(batch_id=7, health_score=65.0, created_at=datetime(2026, 1, 1))
        db = _ReportSession({Batch: batch, Dataset: dataset, DriftReport: report})

        self.assertEqual(get_drift_report_summary(db, 7, SimpleNamespace(id=3))["severity"], "Moderate")

    def test_processing_creates_feature_alerts_and_feature_webhook_payloads(self):
        from unittest.mock import patch
        from app.services.processing_service import process_dataset

        class ProcessingQuery:
            def __init__(self, value):
                self.value = value

            def filter(self, *args):
                return self

            def first(self):
                return self.value

        class ProcessingSession:
            def __init__(self, batch, dataset):
                self.values = {Batch: batch, Dataset: dataset}

            def query(self, model):
                return ProcessingQuery(self.values[model])

            def commit(self):
                pass

            def rollback(self):
                pass

        baseline = SimpleNamespace(
            file_path="baseline.csv",
            profile_data={"numeric_statistics": {"amount": {"mean": 1.0}}},
        )
        dataset = SimpleNamespace(id=4, dataset_type="BATCH", file_path="batch.csv", owner_id=3, profile_data=None)
        batch = SimpleNamespace(id=7, dataset_id=4, baseline_dataset=baseline, status="pending", health_score=None)
        comparison = {
            "psi_results": {"amount": {"psi": 0.3}},
            "ks_results": {"amount": {"drift_detected": True}},
            "chi_square_results": {},
            "js_results": {"amount": {"js_divergence": 0.25}},
            "missing_value_drift": {"amount": {"status": "None"}},
            "health_score": 30.0,
            "numeric_columns": ["amount"],
            "categorical_columns": [],
        }
        alerts = []
        payloads = []
        session = ProcessingSession(batch, dataset)

        with patch("app.utils.tabular.read_tabular_file", return_value=pd.DataFrame({"amount": [10.0, 20.0]})), patch(
            "app.services.processing_service.prepare_dataset_comparison", return_value=comparison
        ), patch("app.services.processing_service.create_drift_report"), patch(
            "app.services.processing_service.create_alert", side_effect=lambda **kwargs: alerts.append(kwargs)
        ), patch("app.services.processing_service.generate_ai_insight", return_value={"insight": "Grounded summary", "recommendation": "Review data"}), patch(
            "app.services.processing_service.create_ai_insight"
        ), patch("app.services.processing_service.send_webhook_notifications", side_effect=lambda **kwargs: payloads.append(kwargs["payload"])):
            process_dataset(session, 7)

        self.assertEqual(batch.status, "done")
        self.assertIsNotNone(dataset.profile_data)
        self.assertEqual(alerts[0]["severity"], "Critical")
        self.assertEqual(payloads[0]["feature"], "amount")
        self.assertEqual(payloads[0]["feature_severity"], "Critical")
        self.assertEqual(payloads[0]["ai_insight"], "Grounded summary")

    def test_health_score_is_bounded_for_actual_metric_results(self):
        psi = calculate_psi(self.baseline, self.batch, ["amount"])
        ks = calculate_ks_test(self.baseline, self.batch, ["amount"])
        chi = calculate_chi_square(self.baseline, self.batch, ["country"])
        js = calculate_js_divergence(self.baseline, self.batch, ["amount"])
        missing = calculate_missing_value_drift(self.baseline, self.batch)
        score = calculate_health_score(psi, ks, chi, js, missing)

        self.assertTrue(math.isfinite(score))
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 100)

    def test_report_persistence_and_json_export_sanitize_non_finite_values(self):
        persistence_db = _ReportSession()
        report = create_drift_report(
            persistence_db,
            batch_id=7,
            psi_results={"amount": {"psi": float("nan")}},
            ks_results={"amount": {"p_value": float("inf")}},
            chi_square_results={},
            js_results={},
            missing_value_drift={},
            health_score=75.0,
        )

        self.assertIsNone(report.psi_results["amount"]["psi"])
        self.assertIsNone(report.ks_results["amount"]["p_value"])

        batch = SimpleNamespace(id=7, dataset_id=4)
        dataset = SimpleNamespace(owner_id=3)
        persisted = SimpleNamespace(
            id=11,
            batch_id=7,
            psi_results={"amount": {"psi": float("nan")}},
            ks_results={},
            chi_square_results={},
            js_results={},
            missing_value_drift={},
            health_score=75.0,
            created_at=datetime(2026, 1, 1),
        )
        export_db = _ReportSession({Batch: batch, Dataset: dataset, DriftReport: persisted})
        response = export_drift_report_json(export_db, 7, SimpleNamespace(id=3))

        self.assertIsNone(json.loads(response.body)["psi_results"]["amount"]["psi"])

        csv_response = export_drift_report_csv(export_db, 7, SimpleNamespace(id=3))
        csv_rows = list(csv.reader(csv_response.body.decode().splitlines()))
        self.assertEqual(csv_rows[0][0], "Feature")
        self.assertEqual(csv_rows[1][0], "amount")
        self.assertEqual(csv_rows[1][1], "")

    def test_export_rejects_a_different_owner(self):
        db = _ReportSession({
            Batch: SimpleNamespace(id=7, dataset_id=4),
            Dataset: SimpleNamespace(owner_id=3),
            DriftReport: None,
        })

        with self.assertRaises(HTTPException) as error:
            export_drift_report_json(db, 7, SimpleNamespace(id=8))

        self.assertEqual(error.exception.status_code, 403)


if __name__ == "__main__":
    unittest.main()
