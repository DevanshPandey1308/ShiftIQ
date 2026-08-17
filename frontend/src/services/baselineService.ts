import api from "@/lib/api";
import type { Baseline } from "@/types/baseline";

export const baselineService = {
  async listBaselines(): Promise<Baseline[]> {
    const response = await api.get<Baseline[]>("/baselines");
    return response.data;
  },

  async getBaseline(baselineId: number): Promise<Baseline> {
    const response = await api.get<Baseline>(`/baselines/${baselineId}`);
    return response.data;
  },

  async uploadBaseline(
    name: string,
    file: File,
    modelId?: number
  ): Promise<Baseline> {
    const formData = new FormData();
    formData.append("name", name);
    formData.append("file", file);
    if (modelId !== undefined) {
      formData.append("model_id", String(modelId));
    }

    const response = await api.post<Baseline>("/baselines/upload", formData);
    return response.data;
  },
};
