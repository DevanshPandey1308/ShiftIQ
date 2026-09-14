import io
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import pandas as pd
from fastapi import HTTPException, UploadFile

from app.core.security import hash_api_key
from app.services.auth_service import create_api_key
from app.services.baseline_service import validate_batch_schema
from app.utils.tabular import read_uploaded_tabular_file


def upload(filename: str, content: bytes) -> UploadFile:
    return UploadFile(filename=filename, file=io.BytesIO(content))


class FakeSession:
    def __init__(self):
        self.added = []
        self.committed = False

    def add(self, value):
        self.added.append(value)

    def commit(self):
        self.committed = True

    def flush(self):
        for value in self.added:
            if getattr(value, "id", None) is None:
                value.id = len(self.added)

    def rollback(self):
        pass

    def refresh(self, value):
        pass


class FakeQuery:
    def __init__(self, value):
        self.value = value

    def filter(self, *args):
        return self

    def first(self):
        return self.value


class FakeTaskSession:
    def __init__(self, records):
        self.records = records
        self.commits = 0
        self.closed = False

    def query(self, model):
        return FakeQuery(self.records[model])

    def commit(self):
        self.commits += 1

    def rollback(self):
        pass

    def close(self):
        self.closed = True


class PhaseOneUnitTests(unittest.TestCase):
    def test_csv_upload_is_read_and_rewound(self):
        file = upload("baseline.csv", b"age,city\n20,Delhi\n30,Mumbai\n")

        dataframe = read_uploaded_tabular_file(file)

        self.assertEqual(list(dataframe.columns), ["age", "city"])
        self.assertEqual(len(dataframe), 2)
        self.assertEqual(file.file.tell(), 0)

    def test_excel_upload_is_read(self):
        buffer = io.BytesIO()
        pd.DataFrame({"age": [20, 30], "city": ["Delhi", "Mumbai"]}).to_excel(
            buffer, index=False
        )

        dataframe = read_uploaded_tabular_file(upload("baseline.xlsx", buffer.getvalue()))

        self.assertEqual(list(dataframe.columns), ["age", "city"])
        self.assertEqual(len(dataframe), 2)

    def test_unsupported_upload_is_rejected(self):
        with self.assertRaises(HTTPException) as error:
            read_uploaded_tabular_file(upload("baseline.json", b"{}"))
        self.assertEqual(error.exception.status_code, 400)

    def test_batch_schema_must_match_baseline(self):
        baseline = SimpleNamespace(file_path="baseline.csv")
        batch = upload("batch.csv", b"city,age\nDelhi,20\n")

        with patch(
            "app.services.baseline_service.read_tabular_file",
            return_value=pd.DataFrame({"age": [20], "city": ["Delhi"]}),
        ):
            with self.assertRaises(HTTPException) as error:
                validate_batch_schema(baseline, batch)

        self.assertEqual(error.exception.status_code, 400)

    def test_baseline_profile_is_persisted_at_upload(self):
        from app.services.baseline_service import create_baseline

        db = FakeSession()
        with patch("app.services.baseline_service.get_object_storage") as get_storage:
            get_storage.return_value.upload_fileobj.return_value = None
            baseline = create_baseline(
                db,
                "base",
                upload("baseline.csv", b"age,city\n20,Delhi\n30,Mumbai\n"),
                SimpleNamespace(id=7),
            )

        self.assertTrue(db.committed)
        self.assertIn("column_names", baseline.profile_data)
        self.assertIn("column_types", baseline.profile_data)
        self.assertIn("missing_value_rates", baseline.profile_data)
        self.assertIn("cardinality", baseline.profile_data)
        self.assertIn("numeric_statistics", baseline.profile_data)
        self.assertIn("categorical_statistics", baseline.profile_data)
        self.assertEqual(baseline.file_path, "baselines/7/1/source.csv")

    def test_baseline_upload_passes_the_original_csv_stream_to_object_storage(self):
        from app.services.baseline_service import create_baseline

        class CaptureStorage:
            def __init__(self):
                self.uploaded = None

            def upload_fileobj(self, key, fileobj):
                fileobj.seek(0)
                self.uploaded = (key, fileobj.read())

            def delete_object(self, key):
                pass

        content = b"age,city\n20,Delhi\n30,Mumbai\n"
        storage = CaptureStorage()
        with patch("app.services.baseline_service.get_object_storage", return_value=storage):
            create_baseline(
                FakeSession(), "base", upload("baseline.csv", content), SimpleNamespace(id=7)
            )

        self.assertEqual(storage.uploaded, ("baselines/7/1/source.csv", content))

    def test_api_key_persists_only_the_hash(self):
        db = FakeSession()
        raw_key = create_api_key(db, SimpleNamespace(id=7))

        self.assertTrue(db.committed)
        self.assertEqual(len(db.added), 1)
        stored_key = db.added[0]
        self.assertEqual(stored_key.owner_id, 7)
        self.assertEqual(stored_key.key_hash, hash_api_key(raw_key))
        self.assertNotEqual(stored_key.key_hash, raw_key)

    def test_ingestion_audit_event_is_persisted_with_owner_context(self):
        from app.services.audit_service import record_audit_event

        db = FakeSession()
        event = record_audit_event(
            db, 7, "baseline_uploaded", "dataset", 3, {"row_count": 2}
        )

        self.assertTrue(db.committed)
        self.assertEqual(event.owner_id, 7)
        self.assertEqual(event.action, "baseline_uploaded")
        self.assertEqual(event.details, {"row_count": 2})

    def test_celery_task_transitions_persisted_job_and_batch(self):
        from app.models.batch import Batch
        from app.models.processing_job import ProcessingJob
        from app.tasks import dataset_tasks

        job = SimpleNamespace(id=9, status="pending", started_at=None, completed_at=None)
        batch = SimpleNamespace(
            id=4,
            status="pending",
            processing_started_at=None,
            processing_completed_at=None,
        )
        db = FakeTaskSession({ProcessingJob: job, Batch: batch})

        with patch.object(dataset_tasks, "SessionLocal", return_value=db), patch.object(
            dataset_tasks, "process_dataset"
        ) as process:
            dataset_tasks.process_blueprint_batch_task(4, 9)

        process.assert_called_once_with(db=db, batch_id=4)
        self.assertEqual(job.status, "done")
        self.assertEqual(batch.status, "done")
        self.assertIsNotNone(job.started_at)
        self.assertIsNotNone(job.completed_at)
        self.assertIsNotNone(batch.processing_started_at)
        self.assertIsNotNone(batch.processing_completed_at)
        self.assertTrue(db.closed)

    def test_celery_task_records_processing_failure(self):
        from app.models.batch import Batch
        from app.models.processing_job import ProcessingJob
        from app.tasks import dataset_tasks

        job = SimpleNamespace(id=9, status="pending", error_message=None, started_at=None, completed_at=None)
        batch = SimpleNamespace(
            id=4,
            status="pending",
            processing_started_at=None,
            processing_completed_at=None,
        )
        db = FakeTaskSession({ProcessingJob: job, Batch: batch})

        with patch.object(dataset_tasks, "SessionLocal", return_value=db), patch.object(
            dataset_tasks, "process_dataset", side_effect=RuntimeError("pipeline failed")
        ):
            with self.assertRaisesRegex(RuntimeError, "pipeline failed"):
                dataset_tasks.process_blueprint_batch_task(4, 9)

        self.assertEqual(job.status, "failed")
        self.assertEqual(job.error_message, "pipeline failed")
        self.assertEqual(batch.status, "failed")
        self.assertIsNotNone(job.completed_at)
        self.assertIsNotNone(batch.processing_completed_at)
        self.assertTrue(db.closed)


if __name__ == "__main__":
    unittest.main()
