import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app.routers import export_router, report_router


class ReportContractRouteTests(unittest.TestCase):
    def test_blueprint_report_and_export_routes_are_in_openapi(self):
        from app.main import app

        paths = app.openapi()["paths"]
        expected = {
            "/reports/{batch_id}",
            "/reports/{batch_id}/features",
            "/reports/{batch_id}/summary",
            "/reports/{batch_id}/ai",
            "/reports/history/{baseline_id}",
            "/reports/compare",
            "/export/{batch_id}/json",
            "/export/{batch_id}/csv",
            "/drift-reports/batch/{batch_id}/export/json",
            "/drift-reports/batch/{batch_id}/export/csv",
        }

        self.assertTrue(expected.issubset(paths))
        self.assertEqual(paths["/reports/compare"]["get"]["parameters"][0]["name"], "a")
        self.assertEqual(paths["/reports/compare"]["get"]["parameters"][1]["name"], "b")

    def test_report_wrappers_preserve_authenticated_user(self):
        db = SimpleNamespace()
        user = SimpleNamespace(id=7)
        report = SimpleNamespace(id=3, batch_id=9)

        with patch.object(report_router, "get_drift_report_by_batch", return_value=report) as get_report:
            self.assertIs(report_router.read_report(9, db, user), report)
        get_report.assert_called_once_with(db, 9, user)

        with patch.object(report_router, "compare_drift_reports", return_value={"batch_a_id": 9}) as compare:
            self.assertEqual(report_router.compare_reports(9, 10, db, user), {"batch_a_id": 9})
        compare.assert_called_once_with(db, 9, 10, user)

    def test_export_wrappers_reuse_persisted_report_services(self):
        db = SimpleNamespace()
        user = SimpleNamespace(id=7)
        json_response = SimpleNamespace(status_code=200)
        csv_response = SimpleNamespace(status_code=200)

        with patch.object(export_router, "export_drift_report_json", return_value=json_response) as export_json:
            self.assertIs(export_router.export_json(9, db, user), json_response)
        export_json.assert_called_once_with(db, 9, user)

        with patch.object(export_router, "export_drift_report_csv", return_value=csv_response) as export_csv:
            self.assertIs(export_router.export_csv(9, db, user), csv_response)
        export_csv.assert_called_once_with(db, 9, user)


if __name__ == "__main__":
    unittest.main()
