from pydantic import BaseModel


class MetricsResponse(BaseModel):
    total_users: int
    total_models: int
    total_baseline_datasets: int
    total_batch_datasets: int
    total_batches: int
    total_drift_reports: int
    total_alerts: int
    total_ai_insights: int
    total_webhooks: int