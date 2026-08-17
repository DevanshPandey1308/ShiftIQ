import api from "@/lib/api";

import type {
  Batch,
  BatchCreate,
  BatchUpdate,
  BatchStatusResponse,
  BatchUploadResponse,
} from "@/types/batch";

export const batchService = {
  async getAll(): Promise<Batch[]> {
    const response = await api.get<Batch[]>("/batches/");
    return response.data;
  },

  async listBatches(baselineId?: number): Promise<Batch[]> {
    const response = await api.get<Batch[]>("/batches", {
      params: baselineId === undefined ? undefined : { baseline_id: baselineId },
    });
    return response.data;
  },

  async uploadBatch(
    baselineId: number,
    name: string,
    file: File
  ): Promise<BatchUploadResponse> {
    const formData = new FormData();
    formData.append("baseline_id", String(baselineId));
    formData.append("name", name);
    formData.append("file", file);

    const response = await api.post<BatchUploadResponse>("/batches/upload", formData);
    return response.data;
  },

  async getBatchStatus(batchId: number): Promise<BatchStatusResponse> {
    const response = await api.get<BatchStatusResponse>(`/batches/${batchId}/status`);
    return response.data;
  },

  async getById(batchId: number): Promise<Batch> {
    const response = await api.get<Batch>(
      `/batches/${batchId}`
    );

    return response.data;
  },

  async create(data: BatchCreate): Promise<Batch> {
    const response = await api.post<Batch>(
      "/batches/",
      data
    );

    return response.data;
  },

  async update(
    batchId: number,
    data: BatchUpdate
  ): Promise<Batch> {
    const response = await api.put<Batch>(
      `/batches/${batchId}`,
      data
    );

    return response.data;
  },

  async delete(batchId: number): Promise<void> {
    await api.delete(`/batches/${batchId}`);
  },
};
