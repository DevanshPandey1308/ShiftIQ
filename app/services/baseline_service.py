from io import BytesIO

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.models.dataset import Dataset
from app.models.ml_model import MLModel
from app.models.user import User
from app.utils.profiler import (
    generate_dataset_profile,
    get_categorical_statistics,
    get_numeric_statistics,
)
from app.utils.tabular import json_safe, read_tabular_bytes, read_tabular_file, read_uploaded_tabular_file
from app.services.storage_service import (
    ObjectStorageError,
    build_baseline_object_key,
    get_object_storage,
)
from app.services.audit_service import record_audit_event


def _get_baseline(db: Session, baseline_id: int, current_user: User) -> Dataset:
    baseline = db.query(Dataset).filter(
        Dataset.id == baseline_id,
        Dataset.dataset_type == "BASELINE"
    ).first()

    if not baseline:
        raise HTTPException(status_code=404, detail="Baseline not found.")

    if baseline.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to access this baseline."
        )

    return baseline


def create_baseline(
    db: Session,
    name: str,
    file: UploadFile,
    current_user: User,
    model_id: int | None = None
) -> Dataset:

    if model_id is not None:
        model = db.query(MLModel).filter(
            MLModel.id == model_id
        ).first()

        if not model:
            raise HTTPException(
                status_code=404,
                detail="ML Model not found."
            )

        if model.owner_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You are not authorized to use this model."
            )

    try:
        file.file.seek(0)
        uploaded_bytes = file.file.read()
    except OSError as exc:
        raise HTTPException(status_code=400, detail="Unable to read the uploaded tabular dataset.") from exc

    dataframe = read_tabular_bytes(file.filename, uploaded_bytes)

    profile = generate_dataset_profile(dataframe)
    profile["numeric_statistics"] = get_numeric_statistics(dataframe)
    profile["categorical_statistics"] = get_categorical_statistics(dataframe)

    baseline = Dataset(
        name=name,
        file_path="",
        owner_id=current_user.id,
        model_id=model_id,
        dataset_type="BASELINE",
        row_count=len(dataframe),
        column_count=len(dataframe.columns),
        profile_data=json_safe(profile)
    )

    db.add(baseline)
    db.flush()

    file_path = build_baseline_object_key(
        current_user.id,
        baseline.id,
        file.filename
    )

    try:
        get_object_storage().upload_fileobj(
            file_path,
            BytesIO(uploaded_bytes)
        )

    except ObjectStorageError as exc:
        # Diagnostic logging so we can see the actual storage failure
        # instead of only returning the generic 503 response.
        print(
            f"BASELINE STORAGE ERROR: {exc!r}",
            flush=True
        )

        db.rollback()

        raise HTTPException(
            status_code=503,
            detail="Unable to store baseline dataset."
        ) from exc

    baseline.file_path = file_path

    try:
        db.commit()
        db.refresh(baseline)

    except Exception:
        try:
            get_object_storage().delete_object(file_path)
        except ObjectStorageError:
            pass

        db.rollback()
        raise

    record_audit_event(
        db,
        current_user.id,
        "baseline_uploaded",
        "dataset",
        baseline.id,
        {
            "model_id": model_id,
            "row_count": baseline.row_count
        },
    )

    return baseline


def get_baselines(
    db: Session,
    current_user: User
) -> list[Dataset]:

    return db.query(Dataset).filter(
        Dataset.owner_id == current_user.id,
        Dataset.dataset_type == "BASELINE"
    ).order_by(
        Dataset.created_at.desc()
    ).all()


def get_baseline(
    db: Session,
    baseline_id: int,
    current_user: User
) -> Dataset:

    return _get_baseline(
        db,
        baseline_id,
        current_user
    )


def delete_baseline(
    db: Session,
    baseline_id: int,
    current_user: User
) -> dict:

    baseline = _get_baseline(
        db,
        baseline_id,
        current_user
    )

    if baseline.baseline_for_batches:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete a baseline that is referenced by batches."
        )

    try:
        get_object_storage().delete_object(
            baseline.file_path
        )

    except ObjectStorageError as exc:
        raise HTTPException(
            status_code=503,
            detail="Unable to delete baseline dataset."
        ) from exc

    db.delete(baseline)
    db.commit()

    return {
        "message": "Baseline deleted successfully."
    }


def validate_batch_schema(
    baseline: Dataset,
    file: UploadFile
) -> dict:

    try:
        baseline_dataframe = read_tabular_file(
            baseline.file_path
        )

    except ObjectStorageError as exc:
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve baseline dataset."
        ) from exc

    batch_dataframe = read_uploaded_tabular_file(file)

    if list(baseline_dataframe.columns) != list(
        batch_dataframe.columns
    ):
        raise HTTPException(
            status_code=400,
            detail="Batch dataset schema must exactly match the baseline schema."
        )

    return {
        "row_count": len(batch_dataframe),
        "column_count": len(batch_dataframe.columns)
    }
