export interface MLModel {
  id: number;
  name: string;
  description: string | null;
  problem_type: string;
  target_column: string;
  model_type: string;
  version: string;
  environment: string;
  status: string;
  owner_id: number;
  created_at: string;
  updated_at: string;
}

export interface MLModelCreate {
  name: string;
  description?: string;
  problem_type: string;
  target_column: string;
  model_type: string;
}

export interface MLModelUpdate {
  name?: string;
  description?: string;
  problem_type?: string;
  target_column?: string;
  model_type?: string;
  version?: string;
  environment?: string;
  status?: string;
}
