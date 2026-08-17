export interface BaselineProfile {
  row_count: number;
  column_count: number;
  column_names: string[];
  column_types: Record<string, string>;
  missing_values: Record<string, number>;
  missing_value_rates: Record<string, number>;
  cardinality: Record<string, number>;
  duplicate_rows: number;
  numeric_statistics: Record<string, Record<string, number | null>>;
  categorical_statistics: Record<string, Record<string, number | string | null>>;
}

export interface Baseline {
  id: number;
  name: string;
  file_path: string;
  owner_id: number;
  model_id: number | null;
  dataset_type: string | null;
  row_count: number | null;
  column_count: number | null;
  profile_data: BaselineProfile | null;
  created_at: string;
}
