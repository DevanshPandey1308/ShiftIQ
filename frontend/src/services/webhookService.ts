import api from "@/lib/api";

export interface Webhook {
  id: number;
  name: string;
  url: string;
  enabled: boolean;
  created_at: string;
}

export interface WebhookCreate {
  name: string;
  url: string;
  enabled?: boolean;
}

export const webhookService = {
  async getAll(): Promise<Webhook[]> {
    const response = await api.get<Webhook[]>(
      "/alerts/webhooks"
    );

    return response.data;
  },

  async create(data: WebhookCreate): Promise<Webhook> {
    const response = await api.post<Webhook>(
      "/alerts/webhooks",
      data
    );

    return response.data;
  },

  async delete(webhookId: number): Promise<void> {
    await api.delete(
      `/alerts/webhooks/${webhookId}`
    );
  },
};
