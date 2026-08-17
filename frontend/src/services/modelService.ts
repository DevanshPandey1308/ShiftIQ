import api from "@/lib/api";

import type {
  MLModel,
  MLModelCreate,
  MLModelUpdate,
} from "@/types/model";

export const modelService = {
  async getAll(): Promise<MLModel[]> {
    const response = await api.get<MLModel[]>("/models/");
    return response.data;
  },

  async getById(modelId: number): Promise<MLModel> {
    const response = await api.get<MLModel>(
      `/models/${modelId}`
    );

    return response.data;
  },

  async create(data: MLModelCreate): Promise<MLModel> {
    const response = await api.post<MLModel>(
      "/models/",
      data
    );

    return response.data;
  },

  async update(
    modelId: number,
    data: MLModelUpdate
  ): Promise<MLModel> {
    const response = await api.put<MLModel>(
      `/models/${modelId}`,
      data
    );

    return response.data;
  },

  async delete(modelId: number): Promise<void> {
    await api.delete(`/models/${modelId}`);
  },

  async uploadBaseline(
    modelId: number,
    name: string,
    file: File
  ): Promise<void> {
    const formData = new FormData();

    formData.append("name", name);
    formData.append("file", file);

    await api.post(
      `/models/${modelId}/baseline`,
      formData
    );
  },
};