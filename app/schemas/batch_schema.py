from datetime import datetime

from pydantic import BaseModel


class BatchCreate(BaseModel):
    dataset_id: int


class BatchUpdate(BaseModel):
    status: str


class BatchResponse(BaseModel):
    id: int
    dataset_id: int
    baseline_dataset_id: int | None
    status: str
    processing_started_at: datetime | None
    processing_completed_at: datetime | None
    health_score: float | None
    created_at: datetime

    model_config = {
        "from_attributes": True
    }


class BatchUploadResponse(BaseModel):
    batch_id: int
    job_id: int
    status: str


class BatchStatusResponse(BaseModel):
    batch_id: int
    job_id: int | None
    status: str
    job_status: str | None
    created_at: datetime
    processing_started_at: datetime | None
    processing_completed_at: datetime | None
    error_message: str | None
