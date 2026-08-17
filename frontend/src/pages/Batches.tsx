import { useEffect, useState } from "react";
import {
  Activity,
  Database,
  RefreshCw,
  Plus,
  Trash2,
} from "lucide-react";

import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

import { batchService } from "@/services/batchService";

import type { Batch, BatchCreate } from "@/types/batch";

interface Dataset {
  id: number;
  name: string;
  model_id: number | null;
  dataset_type: string | null;
  row_count: number | null;
  column_count: number | null;
}

export default function Batches() {
  const [batches, setBatches] = useState<Batch[]>([]);
  const [datasets, setDatasets] = useState<Dataset[]>([]);

  const [selectedDatasetId, setSelectedDatasetId] =
    useState("");

  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false);

  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);

      const [batchResponse, datasetResponse] =
        await Promise.all([
          batchService.getAll(),
          fetchDatasets(),
        ]);

      setBatches(batchResponse);
      setDatasets(datasetResponse);

      if (
        !selectedDatasetId &&
        datasetResponse.length > 0
      ) {
        setSelectedDatasetId(
          String(datasetResponse[0].id)
        );
      }
    } catch (err) {
      console.error("Failed to load batches:", err);
      setError("Unable to load batch data.");
    } finally {
      setLoading(false);
    }
  };

  const fetchDatasets = async (): Promise<Dataset[]> => {
    const response = await fetch(
      "http://127.0.0.1:8000/datasets/",
      {
        headers: {
          Authorization: `Bearer ${localStorage.getItem(
            "shiftIQ_token"
          )}`,
        },
      }
    );

    if (!response.ok) {
      throw new Error(
        `Failed to load datasets: ${response.status}`
      );
    }

    return response.json();
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleCreateBatch = async () => {
    if (!selectedDatasetId) {
      setError("Please select a dataset.");
      return;
    }

    try {
      setCreating(true);
      setError(null);

      const data: BatchCreate = {
        dataset_id: Number(selectedDatasetId),
      };

      await batchService.create(data);

      await loadData();
    } catch (err) {
      console.error("Failed to create batch:", err);
      setError("Unable to create batch.");
    } finally {
      setCreating(false);
    }
  };

  const handleDelete = async (batchId: number) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this batch?"
    );

    if (!confirmed) {
      return;
    }

    try {
      setError(null);

      await batchService.delete(batchId);

      setBatches((current) =>
        current.filter(
          (batch) => batch.id !== batchId
        )
      );
    } catch (err) {
      console.error("Failed to delete batch:", err);
      setError("Unable to delete batch.");
    }
  };

  const getDatasetName = (datasetId: number) => {
    const dataset = datasets.find(
      (item) => item.id === datasetId
    );

    return dataset?.name ?? `Dataset #${datasetId}`;
  };

  if (loading) {
    return (
      <div className="flex min-h-[400px] items-center justify-center">
        <p className="text-slate-500">
          Loading batches...
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-slate-900">
            Batches
          </h1>

          <p className="mt-1 text-slate-500">
            Create and monitor data batches used for drift
            detection.
          </p>
        </div>

        <button
          type="button"
          onClick={loadData}
          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50"
        >
          <RefreshCw className="h-4 w-4" />
          Refresh
        </button>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          {error}
        </div>
      )}

      <Card>
        <CardHeader>
          <CardTitle>Create Batch</CardTitle>
        </CardHeader>

        <CardContent>
          <div className="flex flex-col gap-4 md:flex-row md:items-end">
            <div className="flex-1">
              <label className="mb-2 block text-sm font-medium text-slate-700">
                Dataset
              </label>

              <select
                value={selectedDatasetId}
                onChange={(event) =>
                  setSelectedDatasetId(event.target.value)
                }
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              >
                <option value="">
                  Select a dataset
                </option>

                {datasets.map((dataset) => (
                  <option
                    key={dataset.id}
                    value={dataset.id}
                  >
                    {dataset.name} — ID {dataset.id}
                    {dataset.dataset_type
                      ? ` (${dataset.dataset_type})`
                      : ""}
                  </option>
                ))}
              </select>
            </div>

            <button
              type="button"
              onClick={handleCreateBatch}
              disabled={
                creating || !selectedDatasetId
              }
              className="flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <Plus className="h-4 w-4" />

              {creating
                ? "Processing..."
                : "Create Batch"}
            </button>
          </div>
        </CardContent>
      </Card>

      <div className="grid gap-4">
        {batches.length === 0 ? (
          <Card>
            <CardContent className="flex min-h-[250px] flex-col items-center justify-center text-center">
              <Database className="mb-4 h-10 w-10 text-slate-300" />

              <h2 className="text-lg font-semibold text-slate-900">
                No batches yet
              </h2>

              <p className="mt-1 text-sm text-slate-500">
                Create a batch from an existing dataset to
                start processing.
              </p>
            </CardContent>
          </Card>
        ) : (
          batches.map((batch) => (
            <Card key={batch.id}>
              <CardContent className="p-6">
                <div className="flex flex-col gap-5 md:flex-row md:items-center md:justify-between">
                  <div className="flex items-start gap-4">
                    <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-50">
                      <Activity className="h-5 w-5 text-blue-600" />
                    </div>

                    <div>
                      <h2 className="font-semibold text-slate-900">
                        Batch #{batch.id}
                      </h2>

                      <p className="mt-1 text-sm text-slate-500">
                        {getDatasetName(
                          batch.dataset_id
                        )}
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center gap-3">
                    <span
                      className={`rounded-full px-3 py-1 text-xs font-semibold ${
                        batch.status.toLowerCase() ===
                        "completed"
                          ? "bg-green-50 text-green-700"
                          : batch.status.toLowerCase() ===
                            "failed"
                          ? "bg-red-50 text-red-700"
                          : "bg-amber-50 text-amber-700"
                      }`}
                    >
                      {batch.status}
                    </span>

                    <button
                      type="button"
                      onClick={() =>
                        handleDelete(batch.id)
                      }
                      className="flex items-center gap-2 rounded-lg border border-red-200 px-3 py-2 text-sm font-medium text-red-600 hover:bg-red-50"
                    >
                      <Trash2 className="h-4 w-4" />
                      Delete
                    </button>
                  </div>
                </div>

                <div className="mt-5 grid gap-3 border-t border-slate-100 pt-5 sm:grid-cols-3">
                  <div className="rounded-lg bg-slate-50 p-4">
                    <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                      Dataset
                    </p>

                    <p className="mt-1 font-medium text-slate-800">
                      #{batch.dataset_id}
                    </p>
                  </div>

                  <div className="rounded-lg bg-slate-50 p-4">
                    <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                      Created
                    </p>

                    <p className="mt-1 font-medium text-slate-800">
                      {new Date(
                        batch.created_at
                      ).toLocaleString()}
                    </p>
                  </div>

                  <div className="rounded-lg bg-slate-50 p-4">
                    <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                      Health Score
                    </p>

                    <p className="mt-1 font-medium text-slate-800">
                      {batch.health_score != null
                        ? `${batch.health_score}%`
                        : "N/A"}
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))
        )}
      </div>
    </div>
  );
}