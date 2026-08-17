import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app.celery_app import build_beat_schedule, celery_app
from app.tasks import dataset_tasks


class ScheduledAutoCheckTests(unittest.TestCase):
    def test_beat_schedule_is_opt_in_and_uses_configured_cron_fields(self):
        self.assertEqual(build_beat_schedule(False, "0", "2", "*"), {})

        schedule = build_beat_schedule(True, "15", "3", "1-5")
        entry = schedule["dispatch-scheduled-auto-checks"]
        self.assertEqual(entry["task"], "dispatch_scheduled_auto_checks")
        self.assertEqual(entry["schedule"]._orig_minute, "15")
        self.assertEqual(entry["schedule"]._orig_hour, "3")
        self.assertEqual(entry["schedule"]._orig_day_of_week, "1-5")

    def test_scheduled_dispatch_task_is_registered(self):
        self.assertIn("dispatch_scheduled_auto_checks", celery_app.tasks)
        self.assertIn("process_blueprint_batch_task", celery_app.tasks)

    def test_dispatches_only_successfully_claimed_pending_jobs(self):
        jobs = [SimpleNamespace(id=9, batch_id=39), SimpleNamespace(id=10, batch_id=40)]
        db = SimpleNamespace(commit=lambda: None, rollback=lambda: None, close=lambda: None)
        queued_task = SimpleNamespace(id="celery-39")

        with patch.object(dataset_tasks, "SessionLocal", return_value=db), patch.object(
            dataset_tasks, "_eligible_scheduled_jobs", return_value=jobs
        ), patch.object(dataset_tasks, "_claim_scheduled_job", side_effect=[True, False]), patch.object(
            dataset_tasks.process_blueprint_batch_task, "delay", return_value=queued_task
        ) as delay, patch.object(dataset_tasks, "ProcessingJob"):
            # The post-dispatch bookkeeping query is not relevant to task selection.
            db.query = lambda *args: SimpleNamespace(
                filter=lambda *filters: SimpleNamespace(update=lambda *args, **kwargs: 1)
            )
            result = dataset_tasks.dispatch_scheduled_auto_checks.run()

        delay.assert_called_once_with(39, 9)
        self.assertEqual(result, {"dispatched": 1, "skipped": 1, "failed": 0})

    def test_queue_failure_releases_claim_for_a_future_beat_run(self):
        job = SimpleNamespace(id=9, batch_id=39)
        commits = []
        db = SimpleNamespace(commit=lambda: commits.append("commit"), rollback=lambda: None, close=lambda: None)

        with patch.object(dataset_tasks, "SessionLocal", return_value=db), patch.object(
            dataset_tasks, "_eligible_scheduled_jobs", return_value=[job]
        ), patch.object(dataset_tasks, "_claim_scheduled_job", return_value=True), patch.object(
            dataset_tasks.process_blueprint_batch_task, "delay", side_effect=RuntimeError("broker unavailable")
        ), patch.object(dataset_tasks, "ProcessingJob"):
            updates = []
            db.query = lambda *args: SimpleNamespace(
                filter=lambda *filters: SimpleNamespace(
                    update=lambda values, **kwargs: updates.append(values) or 1
                )
            )
            result = dataset_tasks.dispatch_scheduled_auto_checks.run()

        self.assertEqual(result, {"dispatched": 0, "skipped": 0, "failed": 1})
        self.assertEqual(list(updates[-1].values()), [None])


if __name__ == "__main__":
    unittest.main()
