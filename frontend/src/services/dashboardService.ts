import api from "@/lib/api";

import type {
  DashboardSummary,
  HealthTrendPoint,
  AlertAnalytics,
  RecentActivity,
} from "@/types/dashboard";

export const dashboardService = {
  async getSummary(): Promise<DashboardSummary> {
    const response = await api.get<DashboardSummary>(
      "/dashboard/summary"
    );

    return response.data;
  },

  async getHealthTrend(
    limit = 10
  ): Promise<HealthTrendPoint[]> {
    const response = await api.get<HealthTrendPoint[]>(
      "/dashboard/health-trend",
      {
        params: { limit },
      }
    );

    return response.data;
  },

  async getAlertAnalytics(): Promise<AlertAnalytics> {
    const response = await api.get<AlertAnalytics>(
      "/dashboard/alert-analytics"
    );

    return response.data;
  },

  async getRecentActivity(
    limit = 10
  ): Promise<RecentActivity[]> {
    const response = await api.get<RecentActivity[]>(
      "/dashboard/recent-activity",
      {
        params: { limit },
      }
    );

    return response.data;
  },
};