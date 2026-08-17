export interface Batch {
  id: number;
  dataset_id: number;
  status: string;
  processing_started_at: string | null;
  processing_completed_at: string | null;
  health_score: number | null;
  created_at: string;
}

export interface BatchCreate {
  dataset_id: number;
}

export interface BatchUpdate {
  status: string;
}