from datetime import datetime

from pydantic import BaseModel


class DriftReportResponse(BaseModel):
    id: int

    batch_id: int

    psi_results: dict

    ks_results: dict

    chi_square_results: dict

    js_results: dict

    missing_value_drift: dict | None = None

    health_score: float

    created_at: datetime

    model_config = {
        "from_attributes": True
    }


class FeatureRankingResponse(BaseModel):
    feature: str

    psi: float

    ks_drift: bool

    js_divergence: float

    chi_square_drift: bool = False

    chi_square: float = 0.0

    chi_square_p_value: float = 1.0

    missing_value_drift: dict | None = None

    baseline_statistics: dict | None = None

    batch_statistics: dict | None = None

    severity: str


class BatchComparisonResponse(BaseModel):
    batch_a_id: int
    batch_b_id: int

    health_score_a: float
    health_score_b: float
    health_score_change: float

    health_trend: str

    severity_a: str
    severity_b: str

    psi_comparison: dict
    ks_comparison: dict
    chi_square_comparison: dict
    js_comparison: dict
    missing_value_comparison: dict

class DriftReportSummaryResponse(BaseModel):
    batch_id: int

    status: str

    health_score: float

    severity: str

    processing_started_at: datetime | None

    processing_completed_at: datetime | None

    created_at: datetime

class DriftHistoryItemResponse(BaseModel):
    batch_id: int

    dataset_name: str

    health_score: float

    severity: str

    processed_at: datetime | None

    created_at: datetime

    model_config = {
        "from_attributes": True
    }


class DriftHistoryResponse(BaseModel):
    baseline_dataset_id: int

    model_id: int

    history: list[DriftHistoryItemResponse]
