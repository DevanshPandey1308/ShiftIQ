import json
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import HTTPException

from app.services import ai_insight_service


class AIReportServiceTests(unittest.TestCase):
    def setUp(self):
        self.report = SimpleNamespace(
            health_score=19.6,
            psi_results={"age": {"psi": 0.31, "status": "HIGH"}},
            ks_results={"age": {"ks_statistic": 0.42, "p_value": 0.001, "drift_detected": True}},
            chi_square_results={"city": {"statistic": 18.5, "p_value": 0.002}},
            js_results={"age": {"js_divergence": 0.15}},
            missing_value_drift={"age": {"baseline": 0.01, "batch": 0.09}},
        )

    def test_prompt_uses_only_persisted_drift_report_statistics(self):
        prompt = ai_insight_service._build_ai_report_prompt(self.report)
        payload = json.loads(prompt.split("DRIFT_STATISTICS_JSON:\n", 1)[1])

        self.assertEqual(payload["health_score"], 19.6)
        self.assertEqual(payload["severity"], "critical")
        self.assertEqual(payload["feature_statistics"][0]["feature"], "age")
        self.assertEqual(payload["feature_statistics"][0]["psi"], 0.31)
        self.assertEqual(payload["feature_statistics"][0]["missing_value_drift"], {
            "baseline": 0.01,
            "batch": 0.09,
        })

    def test_generation_returns_provider_text_for_authorized_persisted_report(self):
        response = MagicMock()
        response.read.return_value = b'{"choices": [{"message": {"content": "Investigate age drift."}}]}'
        urlopen_result = MagicMock()
        urlopen_result.__enter__.return_value = response

        with patch.object(ai_insight_service, "get_drift_report_by_batch", return_value=self.report), patch.object(
            ai_insight_service.settings, "AI_REPORT_PROVIDER", "openai"
        ), patch.object(ai_insight_service.settings, "OPENAI_API_KEY", "test-key"), patch.object(
            ai_insight_service.settings, "OPENAI_MODEL", "test-model"
        ), patch.object(ai_insight_service, "urlopen", return_value=urlopen_result) as mocked_urlopen:
            result = ai_insight_service.generate_ai_drift_report(
                SimpleNamespace(), 39, SimpleNamespace(id=7)
            )

        self.assertEqual(result, {
            "batch_id": 39,
            "report": "Investigate age drift.",
            "model": "test-model",
        })
        request_body = json.loads(mocked_urlopen.call_args.args[0].data.decode("utf-8"))
        self.assertIn("DRIFT_STATISTICS_JSON", request_body["messages"][1]["content"])

    def test_missing_provider_configuration_is_a_graceful_service_error(self):
        with patch.object(ai_insight_service, "get_drift_report_by_batch", return_value=self.report), patch.object(
            ai_insight_service.settings, "AI_REPORT_PROVIDER", None
        ), patch.object(ai_insight_service.settings, "OPENAI_API_KEY", None), patch.object(
            ai_insight_service.settings, "OPENAI_MODEL", None
        ):
            with self.assertRaises(HTTPException) as error:
                ai_insight_service.generate_ai_drift_report(
                    SimpleNamespace(), 39, SimpleNamespace(id=7)
                )

        self.assertEqual(error.exception.status_code, 503)

    def test_missing_api_key_explains_how_to_enable_ai_reports(self):
        with patch.object(ai_insight_service.settings, "AI_REPORT_PROVIDER", "openai"), patch.object(
            ai_insight_service.settings, "OPENAI_API_KEY", ""
        ), patch.object(ai_insight_service.settings, "OPENAI_MODEL", "gpt-4.1-mini"):
            with self.assertRaises(HTTPException) as error:
                ai_insight_service._get_ai_report_configuration()

        self.assertEqual(error.exception.status_code, 503)
        self.assertIn("OPENAI_API_KEY", error.exception.detail)

    def test_ollama_generation_returns_local_provider_text(self):
        response = MagicMock()
        response.read.return_value = b'{"response": "Investigate the age distribution shift."}'
        urlopen_result = MagicMock()
        urlopen_result.__enter__.return_value = response

        with patch.object(ai_insight_service, "get_drift_report_by_batch", return_value=self.report), patch.object(
            ai_insight_service.settings, "AI_REPORT_PROVIDER", "ollama"
        ), patch.object(ai_insight_service.settings, "OLLAMA_BASE_URL", "http://localhost:11434"), patch.object(
            ai_insight_service.settings, "OLLAMA_MODEL", "llama3.2:1b"
        ), patch.object(ai_insight_service, "urlopen", return_value=urlopen_result) as mocked_urlopen:
            result = ai_insight_service.generate_ai_drift_report(
                SimpleNamespace(), 39, SimpleNamespace(id=7)
            )

        self.assertEqual(result["model"], "llama3.2:1b")
        self.assertEqual(result["report"], "Investigate the age distribution shift.")
        self.assertEqual(mocked_urlopen.call_args.args[0].full_url, "http://localhost:11434/api/generate")

    def test_authorization_error_from_persisted_report_lookup_is_preserved(self):
        forbidden = HTTPException(status_code=403, detail="You are not authorized to access this batch.")

        with patch.object(ai_insight_service, "get_drift_report_by_batch", side_effect=forbidden), patch.object(
            ai_insight_service, "urlopen"
        ) as mocked_urlopen:
            with self.assertRaises(HTTPException) as error:
                ai_insight_service.generate_ai_drift_report(
                    SimpleNamespace(), 39, SimpleNamespace(id=8)
                )

        self.assertEqual(error.exception.status_code, 403)
        mocked_urlopen.assert_not_called()

    def test_provider_failure_does_not_convert_or_modify_the_drift_report(self):
        with patch.object(ai_insight_service, "get_drift_report_by_batch", return_value=self.report), patch.object(
            ai_insight_service.settings, "AI_REPORT_PROVIDER", "openai"
        ), patch.object(ai_insight_service.settings, "OPENAI_API_KEY", "test-key"), patch.object(
            ai_insight_service.settings, "OPENAI_MODEL", "test-model"
        ), patch.object(ai_insight_service, "urlopen", side_effect=OSError("network unavailable")):
            with self.assertRaises(HTTPException) as error:
                ai_insight_service.generate_ai_drift_report(
                    SimpleNamespace(), 39, SimpleNamespace(id=7)
                )

        self.assertEqual(error.exception.status_code, 502)
        self.assertEqual(self.report.health_score, 19.6)


class AIReportRouteTests(unittest.TestCase):
    def test_ai_report_route_is_registered_in_openapi(self):
        from app.main import app

        operation = app.openapi()["paths"]["/reports/{batch_id}/ai"]["get"]

        self.assertEqual(operation["tags"], ["Reports"])
        self.assertEqual(operation["responses"]["200"]["content"]["application/json"]["schema"]["$ref"], "#/components/schemas/AIReportResponse")


if __name__ == "__main__":
    unittest.main()
