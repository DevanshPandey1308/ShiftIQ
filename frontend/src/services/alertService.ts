import api from "@/lib/api";

export interface Alert {
  id: number;
  batch_id: number;
  severity: string;
  message: string;
  is_resolved: boolean;
  created_at: string;
}

export const alertService = {
  async getAll(): Promise<Alert[]> {
    const response = await api.get<Alert[]>("/alerts/log");

    return response.data;
  },

  async getById(alertId: number): Promise<Alert> {
    const response = await api.get<Alert>(
      `/alerts/${alertId}`
    );

    return response.data;
  },

  async getByBatch(batchId: number): Promise<Alert[]> {
    const response = await api.get<Alert[]>(
      `/alerts/batch/${batchId}`
    );

    return response.data;
  },
};