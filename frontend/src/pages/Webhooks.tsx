import { useCallback, useEffect, useState } from "react";
import { BellRing, Loader2, Plus, RefreshCw, Trash2, Webhook as WebhookIcon } from "lucide-react";

import {
  webhookService,
  type Webhook,
} from "@/services/webhookService";

const initialForm = {
  name: "",
  url: "",
  enabled: true,
};

export default function Webhooks() {
  const [webhooks, setWebhooks] = useState<Webhook[]>([]);
  const [form, setForm] = useState(initialForm);
  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false);
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [error, setError] = useState("");
  const [formError, setFormError] = useState("");

  const loadWebhooks = useCallback(async () => {
    try {
      setLoading(true);
      setError("");
      setWebhooks(await webhookService.getAll());
    } catch (err) {
      console.error(err);
      setError("Failed to load webhooks.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadWebhooks();
  }, [loadWebhooks]);

  async function handleCreate(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError("");

    try {
      setCreating(true);
      const webhook = await webhookService.create({
        name: form.name.trim(),
        url: form.url.trim(),
        enabled: form.enabled,
      });
      setWebhooks((current) => [webhook, ...current]);
      setForm(initialForm);
    } catch (err: any) {
      setFormError(
        err?.response?.data?.detail ||
          "Unable to create webhook. Enter a valid HTTP(S) URL."
      );
    } finally {
      setCreating(false);
    }
  }

  async function handleDelete(webhook: Webhook) {
    if (!window.confirm(`Delete the webhook \"${webhook.name}\"?`)) {
      return;
    }

    try {
      setDeletingId(webhook.id);
      setError("");
      await webhookService.delete(webhook.id);
      setWebhooks((current) => current.filter(({ id }) => id !== webhook.id));
    } catch (err: any) {
      setError(err?.response?.data?.detail || "Unable to delete webhook.");
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <div className="space-y-8 text-slate-900">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <h1 className="text-3xl font-bold">Webhooks</h1>
          <p className="mt-2 text-sm text-slate-600">
            Receive notifications when a batch reaches Moderate or Critical drift.
          </p>
        </div>
        <button
          type="button"
          onClick={() => void loadWebhooks()}
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 shadow-sm transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
        >
          <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
          Refresh
        </button>
      </div>

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-5 flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-50">
            <Plus className="h-5 w-5 text-blue-600" />
          </div>
          <div>
            <h2 className="text-lg font-semibold">Register webhook</h2>
            <p className="text-sm text-slate-500">Choose whether deliveries start enabled.</p>
          </div>
        </div>

        {formError && (
          <div className="mb-5 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            {formError}
          </div>
        )}

        <form onSubmit={handleCreate} className="grid gap-5 lg:grid-cols-[1fr_2fr_auto_auto] lg:items-end">
          <label className="block text-sm font-medium text-slate-700">
            Name
            <input
              value={form.name}
              onChange={(event) => setForm((current) => ({ ...current, name: event.target.value }))}
              required
              maxLength={255}
              placeholder="Production Slack relay"
              className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            />
          </label>

          <label className="block text-sm font-medium text-slate-700">
            URL
            <input
              type="url"
              value={form.url}
              onChange={(event) => setForm((current) => ({ ...current, url: event.target.value }))}
              required
              placeholder="https://example.com/shiftiq-events"
              className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            />
          </label>

          <label className="flex items-center gap-3 rounded-lg border border-slate-200 px-3 py-2.5 text-sm font-medium text-slate-700">
            <input
              type="checkbox"
              checked={form.enabled}
              onChange={(event) => setForm((current) => ({ ...current, enabled: event.target.checked }))}
              className="h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500"
            />
            Enabled
          </label>

          <button
            type="submit"
            disabled={creating}
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {creating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Plus className="h-4 w-4" />}
            {creating ? "Registering..." : "Register"}
          </button>
        </form>
      </section>

      <section className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="flex items-center justify-between border-b border-slate-200 px-6 py-5">
          <div>
            <h2 className="text-lg font-semibold">Your webhooks</h2>
            <p className="mt-1 text-sm text-slate-500">Only your registered endpoints are shown.</p>
          </div>
          <span className="rounded-full bg-slate-100 px-3 py-1 text-sm font-medium text-slate-700">
            {webhooks.length} webhook{webhooks.length === 1 ? "" : "s"}
          </span>
        </div>

        {loading && (
          <div className="flex min-h-48 items-center justify-center gap-2 text-sm text-slate-500">
            <Loader2 className="h-4 w-4 animate-spin" /> Loading webhooks...
          </div>
        )}

        {!loading && error && (
          <div className="px-6 py-12 text-center">
            <p className="text-sm text-red-600">{error}</p>
            <button type="button" onClick={() => void loadWebhooks()} className="mt-3 text-sm font-medium text-blue-600 hover:text-blue-700">
              Try again
            </button>
          </div>
        )}

        {!loading && !error && webhooks.length === 0 && (
          <div className="px-6 py-12 text-center">
            <WebhookIcon className="mx-auto mb-3 h-9 w-9 text-slate-300" />
            <p className="text-sm font-medium text-slate-700">No webhooks registered.</p>
            <p className="mt-1 text-sm text-slate-500">Register an endpoint to receive drift notifications.</p>
          </div>
        )}

        {!loading && !error && webhooks.length > 0 && (
          <div className="divide-y divide-slate-100">
            {webhooks.map((webhook) => (
              <div key={webhook.id} className="flex flex-col gap-4 px-6 py-5 sm:flex-row sm:items-center sm:justify-between">
                <div className="flex min-w-0 items-start gap-3">
                  <BellRing className={`mt-0.5 h-5 w-5 shrink-0 ${webhook.enabled ? "text-emerald-600" : "text-slate-400"}`} />
                  <div className="min-w-0">
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="font-medium text-slate-900">{webhook.name}</h3>
                      <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${webhook.enabled ? "bg-emerald-50 text-emerald-700" : "bg-slate-100 text-slate-600"}`}>
                        {webhook.enabled ? "Enabled" : "Disabled"}
                      </span>
                    </div>
                    <p className="mt-1 truncate text-sm text-slate-500" title={webhook.url}>{webhook.url}</p>
                    <p className="mt-1 text-xs text-slate-400">Registered {new Date(webhook.created_at).toLocaleString()}</p>
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => void handleDelete(webhook)}
                  disabled={deletingId === webhook.id}
                  className="inline-flex items-center justify-center gap-2 self-start rounded-lg border border-red-200 px-3 py-2 text-sm font-medium text-red-600 transition hover:bg-red-50 disabled:cursor-not-allowed disabled:opacity-60 sm:self-auto"
                >
                  {deletingId === webhook.id ? <Loader2 className="h-4 w-4 animate-spin" /> : <Trash2 className="h-4 w-4" />}
                  Delete
                </button>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
