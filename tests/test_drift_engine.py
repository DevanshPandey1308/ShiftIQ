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
        )
        by_feature = {item["feature"]: item for item in ranking}

        self.assertIn("amount", by_feature)
        self.assertIn("country", by_feature)
        self.assertEqual(by_feature["country"]["severity"], "Minor")
        self.assertEqual(by_feature["stable_country"]["severity"], "None")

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
