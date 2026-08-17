export interface Dataset {
  id: number;
  name: string;
  file_path: string;
  owner_id: number;
  model_id: number | null;
  dataset_type: string | null;
  row_count: number | null;
  column_count: number | null;
  created_at: string;
}

export interface DatasetUpdate {
  name: string;
}