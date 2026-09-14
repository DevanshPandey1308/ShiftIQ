from io import BytesIO

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.batch import Batch
from app.models.dataset import Dataset
from app.models.user import User
from app.models.processing_job import ProcessingJob

from app.schemas.batch_schema import (
    BatchCreate,
    BatchUpdate
)

from app.services.processing_service import process_dataset
from app.database.database import SessionLocal
from app.services.baseline_service import _get_baseline, validate_batch_schema
from app.tasks.dataset_tasks import process_blueprint_batch_task
from fastapi import UploadFile
from app.services.storage_service import (
    ObjectStorageError,
    build_batch_object_key,
    get_object_storage,
)
from app.services.audit_service import record_audit_event


def create_batch(
    db: Session,
    batch: BatchCreate,
    current_user: User
):
    dataset = db.query(Dataset).filter(
        Dataset.id == batch.dataset_id
    ).first()

    if not dataset:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    if dataset.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to create a batch for this dataset."
        )

    new_batch = Batch(
        dataset_id=batch.dataset_id,
        status="Pending"
    )

    db.add(new_batch)
    db.commit()
    db.refresh(new_batch)

    # Create a fresh database session for processing
    processing_db = SessionLocal()

    try:
        process_dataset(
            db=processing_db,
            batch_id=new_batch.id
        )
    finally:
        processing_db.close()

    db.refresh(new_batch)

    return new_batch


def get_all_batches(
    db: Session,
    current_user: User
):
    return (
        db.query(Batch)
        .join(Dataset, Batch.dataset_id == Dataset.id)
        .filter(
            Dataset.owner_id == current_user.id
        )
        .all()
    )


def upload_batch(
    db: Session,
    baseline_id: int,
    name: str,
    file: UploadFile,
    current_user: User
) -> dict:
    baseline = _get_baseline(db, baseline_id, current_user)
    try:
        file.file.seek(0)
        uploaded_bytes = file.file.read()
    except OSError as exc:
        raise HTTPException(status_code=400, detail="Unable to read the uploaded tabular dataset.") from exc

    metadata = validate_batch_schema(baseline, file)

    dataset = Dataset(
        name=name,
        file_path="",
        owner_id=current_user.id,
        model_id=baseline.model_id,
        dataset_type="BATCH",
        row_count=metadata["row_count"],
        column_count=metadata["column_count"]
    )
    db.add(dataset)
    db.flush()

    batch = Batch(
        dataset_id=dataset.id,
        baseline_dataset_id=baseline.id,
        status="pending"
    )
    db.add(batch)
    db.flush()

    file_path = build_batch_object_key(current_user.id, batch.id, file.filename)
    try:
        get_object_storage().upload_fileobj(file_path, BytesIO(uploaded_bytes))
    except ObjectStorageError as exc:
        db.rollback()
        raise HTTPException(status_code=503, detail="Unable to store batch dataset.") from exc

    dataset.file_path = file_path

    job = ProcessingJob(batch_id=batch.id, status="pending")
    # Beat only dispatches jobs with no claim. This reserves the manual queue
    # operation without changing the task's status lifecycle.
    job.celery_task_id = "manual-dispatch"
    db.add(job)
    db.commit()
    db.refresh(batch)
    db.refresh(job)

    try:
        task = process_blueprint_batch_task.delay(batch.id, job.id)
        job.celery_task_id = task.id
        db.commit()
    except Exception as exc:
        job.status = "failed"
        job.error_message = "Unable to queue batch processing task."
        batch.status = "failed"
        db.commit()
        raise HTTPException(
            status_code=503,
            detail="Unable to queue batch processing task."
        ) from exc

    record_audit_event(
        db,
        current_user.id,
        "batch_uploaded",
        "batch",
        batch.id,
        {"baseline_dataset_id": baseline.id, "job_id": job.id},
    )

    return {"batch_id": batch.id, "job_id": job.id, "status": job.status}


def get_batch_status(
    db: Session,
    batch_id: int,
    current_user: User
) -> dict:
    batch = get_batch_by_id(db, batch_id, current_user)
    job = batch.processing_job
    return {
        "batch_id": batch.id,
        "job_id": job.id if job else None,
        # The blueprint upload workflow uses lower-case lifecycle states.  Old
        # endpoints may still expose their legacy title-cased values directly.
        "status": (job.status if job else batch.status).lower(),
        "job_status": job.status if job else None,
        "created_at": batch.created_at,
        "processing_started_at": batch.processing_started_at,
        "processing_completed_at": batch.processing_completed_at,
        "error_message": job.error_message if job else None
    }


def get_batch_by_id(
    db: Session,
    batch_id: int,
    current_user: User
):
    batch = db.query(Batch).filter(
        Batch.id == batch_id
    ).first()

    if not batch:
        raise HTTPException(
            status_code=404,
            detail="Batch not found."
        )

    dataset = db.query(Dataset).filter(
        Dataset.id == batch.dataset_id
    ).first()

    if dataset.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to access this batch."
        )

    return batch


def update_batch(
    db: Session,
    batch_id: int,
    batch_data: BatchUpdate,
    current_user: User
):
    batch = db.query(Batch).filter(
        Batch.id == batch_id
    ).first()

    if not batch:
        raise HTTPException(
            status_code=404,
            detail="Batch not found."
        )

    dataset = db.query(Dataset).filter(
        Dataset.id == batch.dataset_id
    ).first()

    if dataset.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to update this batch."
        )

    batch.status = batch_data.status

    db.commit()
    db.refresh(batch)

    return batch


def delete_batch(
    db: Session,
    batch_id: int,
    current_user: User
):
    batch = db.query(Batch).filter(
        Batch.id == batch_id
    ).first()

    if not batch:
        raise HTTPException(
            status_code=404,
            detail="Batch not found."
        )

    dataset = db.query(Dataset).filter(
        Dataset.id == batch.dataset_id
    ).first()

    if dataset.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to delete this batch."
        )

    db.delete(batch)
    db.commit()

    return {
        "message": "Batch deleted successfully."
    }
