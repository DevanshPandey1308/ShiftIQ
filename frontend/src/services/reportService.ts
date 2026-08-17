import api from "../lib/api";

export const reportService = {
  async getRecentReports() {
    const response = await api.get("/reports/history");
    return response.data;
  },
};