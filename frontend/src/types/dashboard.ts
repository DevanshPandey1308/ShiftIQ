export interface LatestBatch {
  id: number;
  status: string;
  health_score: number | null;
  processing_completed_at: string | null;
}

export interface DashboardSummary {
  total_models: number;
  total_datasets: number;
  total_batches: number;
  completed_batches: number;
  failed_batches: number;
  active_alerts: number;
  average_health_score: number | null;
  latest_batch: LatestBatch | null;
}

export interface HealthTrendPoint {
  batch_id: number;
  health_score: number | null;
  processing_completed_at: string | null;
}

export interface AlertAnalytics {
  total_alerts: number;
  high_alerts: number;
  medium_alerts: number;
  low_alerts: number;
}

export interface ModelAnalytics {
  model_id: number;
  model_name: string;
  total_batches: number;
  average_health_score: number | null;
  latest_batch_status: string | null;
}

export interface RecentActivity {
  activity_type: string;
  title: string;
  timestamp: string;
}