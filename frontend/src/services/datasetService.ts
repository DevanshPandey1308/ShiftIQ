import api from "@/lib/api";

import type {
  Dataset,
  DatasetUpdate,
} from "@/types/dataset";

export const datasetService = {
  async getAll(): Promise<Dataset[]> {
    const response = await api.get<Dataset[]>("/datasets/");
    return response.data;
  },

  async getById(datasetId: number): Promise<Dataset> {
    const response = await api.get<Dataset>(
      `/datasets/${datasetId}`
    );

    return response.data;
  },

  async getProfile(datasetId: number): Promise<unknown> {
    const response = await api.get(
      `/datasets/${datasetId}/profile`
    );

    return response.data;
  },

  async create(
    name: string,
    file: File
  ): Promise<Dataset> {
    const formData = new FormData();

    formData.append("name", name);
    formData.append("file", file);

    const response = await api.post<Dataset>(
      "/datasets/",
      formData
    );

    return response.data;
  },

  async update(
    datasetId: number,
    data: DatasetUpdate
  ): Promise<Dataset> {
    const response = await api.put<Dataset>(
      `/datasets/${datasetId}`,
      data
    );

    return response.data;
  },

  async delete(datasetId: number): Promise<void> {
    await api.delete(`/datasets/${datasetId}`);
  },

  async uploadBaseline(
    modelId: number,
    name: string,
    file: File
  ): Promise<Dataset> {
    const formData = new FormData();

    formData.append("name", name);
    formData.append("file", file);

    const response = await api.post<Dataset>(
      `/models/${modelId}/baseline`,
      formData
    );

    return response.data;
  },

  async uploadBatch(
    modelId: number,
    name: string,
    file: File
  ): Promise<Dataset> {
    const formData = new FormData();

    formData.append("name", name);
    formData.append("file", file);

    const response = await api.post<Dataset>(
      `/models/${modelId}/batch`,
      formData
    );

    return response.data;
  },
};