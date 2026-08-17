import api from "@/lib/api";

import type {
  Batch,
  BatchCreate,
  BatchUpdate,
} from "@/types/batch";

export const batchService = {
  async getAll(): Promise<Batch[]> {
    const response = await api.get<Batch[]>("/batches/");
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