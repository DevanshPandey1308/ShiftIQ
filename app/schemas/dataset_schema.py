from datetime import datetime

from pydantic import BaseModel, Field


class DatasetCreate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=100
    )


class DatasetUpdate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=100
    )


class DatasetResponse(BaseModel):
    id: int

    name: str

    file_path: str

    owner_id: int

    model_id: int | None

    dataset_type: str | None

    row_count: int | None

    column_count: int | None

    profile_data: dict | None = None

    created_at: datetime

    model_config = {
        "from_attributes": True
    }


class BaselineResponse(DatasetResponse):
    pass
