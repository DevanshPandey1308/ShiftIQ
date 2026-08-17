import api from "@/lib/api";

import type {
  DriftReport,
  FeatureRanking,
  DriftReportSummary,
  DriftHistory,
  BatchComparison,
  AIReport,
} from "@/types/driftReport";

export const driftReportService = {
  async getAll(): Promise<DriftReport[]> {
    const response = await api.get<DriftReport[]>(
      "/drift-reports/"
    );

    return response.data;
  },

  async getById(reportId: number): Promise<DriftReport> {
    const response = await api.get<DriftReport>(
      `/drift-reports/${reportId}`
    );

    return response.data;
  },

  async getByBatch(batchId: number): Promise<DriftReport> {
    const response = await api.get<DriftReport>(
      `/drift-reports/batch/${batchId}`
    );

    return response.data;
  },

  async getFeatures(
    batchId: number
  ): Promise<FeatureRanking[]> {
    const response = await api.get<FeatureRanking[]>(
      `/drift-reports/batch/${batchId}/features`
    );

    return response.data;
  },

  async getSummary(
    batchId: number
  ): Promise<DriftReportSummary> {
    const response = await api.get<DriftReportSummary>(
      `/drift-reports/batch/${batchId}/summary`
    );

    return response.data;
  },

  async compare(
    batchA: number,
    batchB: number
  ): Promise<BatchComparison> {
    const response = await api.get<BatchComparison>(
      "/drift-reports/compare",
      {
        params: {
          batch_a: batchA,
          batch_b: batchB,
        },
      }
    );

    return response.data;
  },

  async getHistory(
    baselineDatasetId: number
  ): Promise<DriftHistory> {
    const response = await api.get<DriftHistory>(
      `/drift-reports/history/${baselineDatasetId}`
    );

    return response.data;
  },

  async downloadJSON(batchId: number): Promise<Blob> {
    const response = await api.get(
      `/drift-reports/batch/${batchId}/export/json`,
      {
        responseType: "blob",
      }
    );

    return response.data;
  },

  async downloadCSV(batchId: number): Promise<Blob> {
    const response = await api.get(
      `/drift-reports/batch/${batchId}/export/csv`,
      {
        responseType: "blob",
      }
    );

    return response.data;
  },

  async getAIReport(batchId: number): Promise<AIReport> {
    const response = await api.get<AIReport>(`/reports/${batchId}/ai`);
    return response.data;
  },
};
