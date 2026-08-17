export interface DriftReport {
  id: number;
  batch_id: number;
  psi_results: Record<string, any>;
  ks_results: Record<string, any>;
  chi_square_results: Record<string, any>;
  js_results: Record<string, any>;
  missing_value_drift: Record<string, any> | null;
  health_score: number;
  created_at: string;
}

export interface FeatureRanking {
  feature: string;
  psi: number;
  ks_drift: boolean;
  js_divergence: number;
  severity: string;
}

export interface DriftReportSummary {
  batch_id: number;
  status: string;
  health_score: number;
  severity: string;
  processing_started_at: string | null;
  processing_completed_at: string | null;
  created_at: string;
}

export interface DriftHistoryItem {
  batch_id: number;
  dataset_name: string;
  health_score: number;
  severity: string;
  processed_at: string | null;
  created_at: string;
}

export interface DriftHistory {
  baseline_dataset_id: number;
  model_id: number;
  history: DriftHistoryItem[];
}

export interface BatchComparison {
  batch_a_id: number;
  batch_b_id: number;
  health_score_a: number;
  health_score_b: number;
  health_score_change: number;
  health_trend: string;
  psi_comparison: Record<string, any>;
  ks_comparison: Record<string, any>;
  chi_square_comparison: Record<string, any>;
  js_comparison: Record<string, any>;
  missing_value_comparison: Record<string, any>;
}

export interface AIReport {
  batch_id: number;
  report: string;
  model: string;
}
