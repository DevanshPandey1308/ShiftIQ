import unittest
from unittest.mock import patch

from app.services import prometheus_metrics
from app.tasks import dataset_tasks


class PrometheusObservabilityTests(unittest.TestCase):
    def test_processing_metric_helpers_record_success_failure_duration_and_health(self):
        started = prometheus_metrics.start_batch_processing()
        prometheus_metrics.complete_batch_processing(started, 19.6)
        failed_started = prometheus_metrics.start_batch_processing()
        prometheus_metrics.fail_batch_processing(failed_started)

        content, media_type = prometheus_metrics.render_prometheus_metrics()
        rendered = content.decode("utf-8")
        self.assertIn("shiftiq_batch_processing_attempts_total", rendered)
        self.assertIn("shiftiq_batch_processing_successes_total", rendered)
        self.assertIn("shiftiq_batch_processing_failures_total", rendered)
        self.assertIn("shiftiq_batch_processing_duration_seconds", rendered)
        self.assertIn("shiftiq_drift_health_score", rendered)
        self.assertTrue(media_type.startswith("text/plain"))

    def test_processing_task_records_success_metrics(self):
        from tests.test_phase_one import FakeTaskSession
        from app.models.batch import Batch
        from app.models.processing_job import ProcessingJob

        job = type("Job", (), {"id": 9, "status": "pending", "started_at": None, "completed_at": None})()
        batch = type("BatchRecord", (), {
            "id": 4, "status": "pending", "health_score": 19.6,
            "processing_started_at": None, "processing_completed_at": None,
        })()
        db = FakeTaskSession({ProcessingJob: job, Batch: batch})

        with patch.object(dataset_tasks, "SessionLocal", return_value=db), patch.object(
            dataset_tasks, "process_dataset"
        ), patch.object(dataset_tasks, "start_batch_processing", return_value=1.0), patch.object(
            dataset_tasks, "complete_batch_processing"
        ) as completed:
            dataset_tasks.process_blueprint_batch_task(4, 9)

        completed.assert_called_once_with(1.0, 19.6)

    def test_processing_task_records_failure_metrics(self):
        from tests.test_phase_one import FakeTaskSession
        from app.models.batch import Batch
        from app.models.processing_job import ProcessingJob

        job = type("Job", (), {"id": 9, "status": "pending", "error_message": None, "started_at": None, "completed_at": None})()
        batch = type("BatchRecord", (), {
            "id": 4, "status": "pending", "processing_started_at": None,
            "processing_completed_at": None,
        })()
        db = FakeTaskSession({ProcessingJob: job, Batch: batch})

        with patch.object(dataset_tasks, "SessionLocal", return_value=db), patch.object(
            dataset_tasks, "process_dataset", side_effect=RuntimeError("pipeline failed")
        ), patch.object(dataset_tasks, "start_batch_processing", return_value=1.0), patch.object(
            dataset_tasks, "fail_batch_processing"
        ) as failed:
            with self.assertRaisesRegex(RuntimeError, "pipeline failed"):
                dataset_tasks.process_blueprint_batch_task(4, 9)

        failed.assert_called_once_with(1.0)

    def test_prometheus_endpoint_is_registered_without_high_cardinality_labels(self):
        from app.main import app

        self.assertIn("/metrics/prometheus", app.openapi()["paths"])
        content, _ = prometheus_metrics.render_prometheus_metrics()
        rendered = content.decode("utf-8")
        self.assertNotIn("batch_id=", rendered)
        self.assertNotIn("dataset_id=", rendered)
        self.assertNotIn("user_id=", rendered)


if __name__ == "__main__":
    unittest.main()
