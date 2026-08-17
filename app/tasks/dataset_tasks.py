from app.celery_app import celery_app

from app.database.database import SessionLocal

from app.services.processing_service import process_dataset
from app.models.processing_job import ProcessingJob
from app.models.batch import Batch
from app.models.dataset import Dataset
from app.services.prometheus_metrics import (
    complete_batch_processing,
    fail_batch_processing,
    start_batch_processing,
)
from datetime import datetime
from uuid import uuid4


@celery_app.task(name="process_dataset_task")
def process_dataset_task(batch_id: int):
    """
    Background task that processes a dataset batch.
    """

    db = SessionLocal()

    try:
        process_dataset(
            db=db,
            batch_id=batch_id
        )

    finally:
        db.close()


@celery_app.task(name="process_blueprint_batch_task")
def process_blueprint_batch_task(batch_id: int, job_id: int):
    db = SessionLocal()
    metric_started_at = None
    try:
        job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
        batch = db.query(Batch).filter(Batch.id == batch_id).first()
        if not job or not batch:
            raise ValueError("Batch processing job not found.")

        job.status = "processing"
        job.started_at = datetime.utcnow()
        batch.status = "processing"
        batch.processing_started_at = job.started_at
        db.commit()
        metric_started_at = start_batch_processing()

        process_dataset(db=db, batch_id=batch_id)

        job.status = "completed"
        job.completed_at = datetime.utcnow()
        batch.status = "completed"
        batch.processing_completed_at = job.completed_at
        db.commit()
        complete_batch_processing(metric_started_at, getattr(batch, "health_score", None))
    except Exception as exc:
        db.rollback()
        job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
        batch = db.query(Batch).filter(Batch.id == batch_id).first()
        if job:
            job.status = "failed"
            job.error_message = str(exc)[:1000]
            job.completed_at = datetime.utcnow()
        if batch:
            batch.status = "failed"
            batch.processing_completed_at = datetime.utcnow()
        db.commit()
        if metric_started_at is not None:
            fail_batch_processing(metric_started_at)
        raise
    finally:
        db.close()


def _eligible_scheduled_jobs(db):
    return (
        db.query(ProcessingJob)
        .join(Batch, ProcessingJob.batch_id == Batch.id)
        .join(Dataset, Batch.dataset_id == Dataset.id)
        .filter(
            ProcessingJob.status == "pending",
            ProcessingJob.celery_task_id.is_(None),
            Batch.status == "pending",
            Dataset.dataset_type == "BATCH",
        )
        .all()
    )


def _claim_scheduled_job(db, job_id: int, claim_id: str) -> bool:
    claimed = (
        db.query(ProcessingJob)
        .filter(
            ProcessingJob.id == job_id,
            ProcessingJob.status == "pending",
            ProcessingJob.celery_task_id.is_(None),
        )
        .update({ProcessingJob.celery_task_id: claim_id}, synchronize_session=False)
    )
    return claimed == 1


@celery_app.task(name="dispatch_scheduled_auto_checks")
def dispatch_scheduled_auto_checks():
    """Queue unclaimed pending uploads through the existing Phase 1 task."""
    db = SessionLocal()
    dispatched = 0
    skipped = 0
    failed = 0

    try:
        for job in _eligible_scheduled_jobs(db):
            claim_id = f"scheduled-dispatch:{uuid4().hex}"
            if not _claim_scheduled_job(db, job.id, claim_id):
                skipped += 1
                continue

            db.commit()
            try:
                task = process_blueprint_batch_task.delay(job.batch_id, job.id)
                (
                    db.query(ProcessingJob)
                    .filter(
                        ProcessingJob.id == job.id,
                        ProcessingJob.celery_task_id == claim_id,
                    )
                    .update({ProcessingJob.celery_task_id: task.id}, synchronize_session=False)
                )
                db.commit()
                dispatched += 1
            except Exception:
                db.rollback()
                (
                    db.query(ProcessingJob)
                    .filter(
                        ProcessingJob.id == job.id,
                        ProcessingJob.celery_task_id == claim_id,
                    )
                    .update({ProcessingJob.celery_task_id: None}, synchronize_session=False)
                )
                db.commit()
                failed += 1
    finally:
        db.close()

    return {"dispatched": dispatched, "skipped": skipped, "failed": failed}
