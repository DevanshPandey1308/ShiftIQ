export interface Batch {
  id: number;
  dataset_id: number;
  baseline_dataset_id: number | null;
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

export interface BatchUploadResponse {
  batch_id: number;
  job_id: number;
  status: string;
}

export interface BatchStatusResponse {
  batch_id: number;
  job_id: number | null;
  status: string;
  job_status: string | null;
  created_at: string;
  processing_started_at: string | null;
  processing_completed_at: string | null;
  error_message: string | null;
}
