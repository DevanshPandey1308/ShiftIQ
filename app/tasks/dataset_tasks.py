from app.celery_app import celery_app

from app.database.database import SessionLocal

from app.services.processing_service import process_dataset
from app.models.processing_job import ProcessingJob
from app.models.batch import Batch
from datetime import datetime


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

        process_dataset(db=db, batch_id=batch_id)

        job.status = "completed"
        job.completed_at = datetime.utcnow()
        batch.status = "completed"
        batch.processing_completed_at = job.completed_at
        db.commit()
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
        raise
    finally:
        db.close()
