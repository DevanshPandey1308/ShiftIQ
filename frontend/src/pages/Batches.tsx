import { useCallback, useEffect, useRef, useState } from "react";
import { Activity, Database, Loader2, RefreshCw, Upload } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { baselineService } from "@/services/baselineService";
import { batchService } from "@/services/batchService";
import type { Baseline } from "@/types/baseline";
import type { Batch, BatchStatusResponse } from "@/types/batch";

const POLL_INTERVAL_MS = 2500;
const terminalStatuses = new Set(["completed", "failed"]);

function errorMessage(error: any, fallback: string) {
  return error?.response?.data?.detail || fallback;
}

function displayStatus(status: string) {
  return status ? `${status.charAt(0).toUpperCase()}${status.slice(1)}` : "Pending";
}

export default function Batches() {
  const [baselines, setBaselines] = useState<Baseline[]>([]);
  const [batches, setBatches] = useState<Batch[]>([]);
  const [statuses, setStatuses] = useState<Record<number, BatchStatusResponse>>({});
  const [selectedBaselineId, setSelectedBaselineId] = useState("");
  const [name, setName] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const mountedRef = useRef(true);
  const timersRef = useRef(new Map<number, ReturnType<typeof window.setTimeout>>());
  const pollingIdsRef = useRef(new Set<number>());

  const stopPolling = useCallback((batchId: number) => {
    const timer = timersRef.current.get(batchId);
    if (timer !== undefined) {
      window.clearTimeout(timer);
      timersRef.current.delete(batchId);
    }
    pollingIdsRef.current.delete(batchId);
  }, []);

  const pollStatus = useCallback(async (batchId: number) => {
    try {
      const status = await batchService.getBatchStatus(batchId);
      if (!mountedRef.current) return;
      setStatuses((current) => ({ ...current, [batchId]: status }));
      if (terminalStatuses.has(status.status)) {
        stopPolling(batchId);
        return;
      }
      timersRef.current.set(batchId, window.setTimeout(() => void pollStatus(batchId), POLL_INTERVAL_MS));
    } catch (requestError) {
      if (!mountedRef.current) return;
      setStatuses((current) => ({
        ...current,
        [batchId]: {
          batch_id: batchId,
          job_id: current[batchId]?.job_id ?? null,
          status: "failed",
          job_status: "failed",
          created_at: current[batchId]?.created_at ?? new Date().toISOString(),
          processing_started_at: current[batchId]?.processing_started_at ?? null,
          processing_completed_at: new Date().toISOString(),
          error_message: errorMessage(requestError, "Unable to retrieve processing status."),
        },
      }));
      stopPolling(batchId);
    }
  }, [stopPolling]);

  const startPolling = useCallback((batchId: number) => {
    if (!pollingIdsRef.current.has(batchId)) {
      pollingIdsRef.current.add(batchId);
      void pollStatus(batchId);
    }
  }, [pollStatus]);

  const loadData = useCallback(async (baselineId?: number) => {
    try {
      setLoading(true);
      setError(null);
      const [baselineData, batchData] = await Promise.all([
        baselineService.listBaselines(),
        batchService.listBatches(baselineId),
      ]);
      if (!mountedRef.current) return;
      setBaselines(baselineData);
      setBatches(batchData);
      batchData
        .filter((batch) => !terminalStatuses.has(batch.status.toLowerCase()))
        .forEach((batch) => startPolling(batch.id));
    } catch (requestError) {
      if (mountedRef.current) setError(errorMessage(requestError, "Unable to load baselines and batches."));
    } finally {
      if (mountedRef.current) setLoading(false);
    }
  }, [startPolling]);

  useEffect(() => {
    mountedRef.current = true;
    void loadData();
    return () => {
      mountedRef.current = false;
      timersRef.current.forEach((timer) => window.clearTimeout(timer));
      timersRef.current.clear();
      pollingIdsRef.current.clear();
    };
  }, [loadData]);

  const handleBaselineFilter = (value: string) => {
    setSelectedBaselineId(value);
    void loadData(value ? Number(value) : undefined);
  };

  const handleUpload = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!selectedBaselineId) return setError("Please select a baseline.");
    if (!name.trim()) return setError("Batch name is required.");
    if (!file) return setError("Please select a CSV or Excel file.");

    try {
      setUploading(true);
      setError(null);
      setSuccess(null);
      const result = await batchService.uploadBatch(Number(selectedBaselineId), name.trim(), file);
      setSuccess(`Batch #${result.batch_id} queued for processing.`);
      setStatuses((current) => ({
        ...current,
        [result.batch_id]: {
          batch_id: result.batch_id, job_id: result.job_id, status: result.status,
          job_status: result.status, created_at: new Date().toISOString(),
          processing_started_at: null, processing_completed_at: null, error_message: null,
        },
      }));
      setName("");
      setFile(null);
      await loadData(Number(selectedBaselineId));
      startPolling(result.batch_id);
    } catch (requestError) {
      setError(errorMessage(requestError, "Unable to upload batch."));
    } finally {
      setUploading(false);
    }
  };

  if (loading) return <div className="flex min-h-[400px] items-center justify-center text-slate-500">Loading batches...</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div><h1 className="text-3xl font-bold tracking-tight text-slate-900">Batches</h1><p className="mt-1 text-slate-500">Upload a batch against a baseline and monitor asynchronous processing.</p></div>
        <button type="button" onClick={() => void loadData(selectedBaselineId ? Number(selectedBaselineId) : undefined)} className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50"><RefreshCw className="h-4 w-4" /> Refresh</button>
      </div>
      {error && <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>}
      {success && <div className="rounded-lg border border-green-200 bg-green-50 px-4 py-3 text-sm text-green-700">{success}</div>}
      <Card><CardHeader><CardTitle>Upload Batch</CardTitle></CardHeader><CardContent>
        <form onSubmit={handleUpload} className="grid gap-4 md:grid-cols-2 xl:grid-cols-4 xl:items-end">
          <label className="block text-sm font-medium text-slate-700">Baseline<select value={selectedBaselineId} onChange={(event) => handleBaselineFilter(event.target.value)} className="mt-2 w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"><option value="">Select a baseline</option>{baselines.map((baseline) => <option key={baseline.id} value={baseline.id}>{baseline.name} — ID {baseline.id}</option>)}</select></label>
          <label className="block text-sm font-medium text-slate-700">Batch name<input value={name} onChange={(event) => setName(event.target.value)} required className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100" placeholder="e.g. August import" /></label>
          <label className="block text-sm font-medium text-slate-700">CSV or Excel file<input type="file" accept=".csv,.xlsx,.xls" onChange={(event) => setFile(event.target.files?.[0] ?? null)} required className="mt-2 block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm" /></label>
          <button type="submit" disabled={uploading || !selectedBaselineId} className="flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50">{uploading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Upload className="h-4 w-4" />}{uploading ? "Uploading..." : "Upload batch"}</button>
        </form>
        {baselines.length === 0 && <p className="mt-4 text-sm text-amber-700">Upload a baseline before uploading a batch.</p>}
      </CardContent></Card>
      <div className="grid gap-4">
        {batches.length === 0 ? <Card><CardContent className="flex min-h-[180px] flex-col items-center justify-center text-center"><Database className="mb-3 h-10 w-10 text-slate-300" /><p className="text-sm text-slate-500">No batches found for this baseline.</p></CardContent></Card> : batches.map((batch) => {
          const status = statuses[batch.id];
          const value = (status?.status ?? batch.status).toLowerCase();
          const statusClass = value === "completed" ? "bg-green-50 text-green-700" : value === "failed" ? "bg-red-50 text-red-700" : value === "processing" ? "bg-blue-50 text-blue-700" : "bg-amber-50 text-amber-700";
          return <Card key={batch.id}><CardContent className="p-6"><div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between"><div className="flex items-start gap-4"><div className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-50"><Activity className="h-5 w-5 text-blue-600" /></div><div><h2 className="font-semibold text-slate-900">Batch #{batch.id}</h2><p className="mt-1 text-sm text-slate-500">Baseline #{batch.baseline_dataset_id ?? "—"}</p></div></div><span className={`rounded-full px-3 py-1 text-xs font-semibold ${statusClass}`}>{displayStatus(value)}</span></div><div className="mt-5 grid gap-3 border-t border-slate-100 pt-5 sm:grid-cols-3"><div className="rounded-lg bg-slate-50 p-4"><p className="text-xs font-medium uppercase tracking-wide text-slate-400">Job</p><p className="mt-1 font-medium text-slate-800">{status?.job_id ?? "Pending"}</p></div><div className="rounded-lg bg-slate-50 p-4"><p className="text-xs font-medium uppercase tracking-wide text-slate-400">Started</p><p className="mt-1 text-sm font-medium text-slate-800">{status?.processing_started_at ? new Date(status.processing_started_at).toLocaleString() : "Not started"}</p></div><div className="rounded-lg bg-slate-50 p-4"><p className="text-xs font-medium uppercase tracking-wide text-slate-400">Health score</p><p className="mt-1 font-medium text-slate-800">{batch.health_score != null ? `${batch.health_score}%` : "Pending"}</p></div></div>{status?.error_message && <p className="mt-4 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{status.error_message}</p>}</CardContent></Card>;
        })}
      </div>
    </div>
  );
}
