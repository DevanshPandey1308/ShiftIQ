import { useEffect, useState } from "react";

import {
  Database,
  Upload,
  RefreshCw,
  Trash2,
  FileText,
  Activity,
} from "lucide-react";

import { datasetService } from "@/services/datasetService";
import { modelService } from "@/services/modelService";

import type { Dataset } from "@/types/dataset";
import type { MLModel } from "@/types/model";

export default function Datasets() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [models, setModels] = useState<MLModel[]>([]);

  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);

  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const [showUpload, setShowUpload] = useState(false);

  const [name, setName] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [modelId, setModelId] = useState("");
  const [datasetType, setDatasetType] = useState<
    "BASELINE" | "BATCH"
  >("BASELINE");

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);

      const [datasetData, modelData] = await Promise.all([
        datasetService.getAll(),
        modelService.getAll(),
      ]);

      setDatasets(datasetData);
      setModels(modelData);
    } catch (err) {
      console.error("Failed to load datasets:", err);
      setError("Unable to load datasets.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const resetForm = () => {
    setName("");
    setFile(null);
    setModelId("");
    setDatasetType("BASELINE");
  };

  const handleUpload = async (
    event: React.FormEvent<HTMLFormElement>
  ) => {
    event.preventDefault();

    if (!name.trim()) {
      setError("Dataset name is required.");
      return;
    }

    if (!file) {
      setError("Please select a CSV or Excel file.");
      return;
    }

    if (!modelId) {
      setError("Please select an ML model.");
      return;
    }

    try {
      setUploading(true);
      setError(null);
      setSuccess(null);

      const selectedModelId = Number(modelId);

      if (datasetType === "BASELINE") {
        await datasetService.uploadBaseline(
          selectedModelId,
          name.trim(),
          file
        );
      } else {
        await datasetService.uploadBatch(
          selectedModelId,
          name.trim(),
          file
        );
      }

      setSuccess(
        datasetType === "BASELINE"
          ? "Baseline dataset uploaded successfully."
          : "Batch dataset uploaded successfully."
      );

      resetForm();
      setShowUpload(false);

      await loadData();
    } catch (err: any) {
      console.error("Dataset upload failed:", err);

      const detail =
        err?.response?.data?.detail ||
        "Failed to upload dataset.";

      setError(detail);
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (datasetId: number) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this dataset?"
    );

    if (!confirmed) {
      return;
    }

    try {
      setError(null);
      setSuccess(null);

      await datasetService.delete(datasetId);

      setSuccess("Dataset deleted successfully.");

      await loadData();
    } catch (err: any) {
      console.error("Failed to delete dataset:", err);

      const detail =
        err?.response?.data?.detail ||
        "Failed to delete dataset.";

      setError(detail);
    }
  };

  const getDatasetTypeLabel = (
    datasetType: string | null
  ) => {
    if (!datasetType) {
      return "GENERAL";
    }

    return datasetType;
  };

  const getModelName = (
    datasetModelId: number | null
  ) => {
    if (!datasetModelId) {
      return "Not linked";
    }

    const model = models.find(
      (item) => item.id === datasetModelId
    );

    return model?.name || `Model #${datasetModelId}`;
  };

  if (loading) {
    return (
      <div className="flex min-h-[400px] items-center justify-center">
        <p className="text-slate-500">
          Loading datasets...
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-slate-900">
            Datasets
          </h1>

          <p className="mt-2 text-slate-500">
            Manage baseline and incoming datasets used by
            ShiftIQ.
          </p>
        </div>

        <div className="flex gap-3">
          <button
            type="button"
            onClick={loadData}
            className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50"
          >
            <RefreshCw className="h-4 w-4" />
            Refresh
          </button>

          <button
            type="button"
            onClick={() => {
              setError(null);
              setSuccess(null);
              setShowUpload(true);
            }}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white shadow-sm hover:bg-blue-700"
          >
            <Upload className="h-4 w-4" />
            Upload Dataset
          </button>
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {success && (
        <div className="rounded-lg border border-green-200 bg-green-50 px-4 py-3 text-sm text-green-700">
          {success}
        </div>
      )}

      {datasets.length === 0 ? (
        <div className="rounded-xl border border-slate-200 bg-white p-12 text-center shadow-sm">
          <Database className="mx-auto h-12 w-12 text-slate-300" />

          <h2 className="mt-4 text-xl font-semibold text-slate-900">
            No datasets registered
          </h2>

          <p className="mx-auto mt-2 max-w-md text-sm text-slate-500">
            Upload a baseline dataset to establish the
            reference distribution for your ML model.
          </p>

          <button
            type="button"
            onClick={() => setShowUpload(true)}
            className="mt-6 inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
          >
            <Upload className="h-4 w-4" />
            Upload Dataset
          </button>
        </div>
      ) : (
        <div className="grid gap-5">
          {datasets.map((dataset) => (
            <div
              key={dataset.id}
              className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
            >
              <div className="flex items-start justify-between">
                <div className="flex items-start gap-4">
                  <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-50">
                    <FileText className="h-6 w-6 text-blue-600" />
                  </div>

                  <div>
                    <h2 className="text-lg font-semibold text-slate-900">
                      {dataset.name}
                    </h2>

                    <p className="mt-1 text-sm text-slate-500">
                      {getModelName(dataset.model_id)}
                    </p>
                  </div>
                </div>

                <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700">
                  {getDatasetTypeLabel(
                    dataset.dataset_type
                  )}
                </span>
              </div>

              <div className="mt-6 grid gap-4 sm:grid-cols-4">
                <div className="rounded-lg bg-slate-50 p-4">
                  <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                    Rows
                  </p>

                  <p className="mt-1 text-lg font-semibold text-slate-900">
                    {dataset.row_count ?? "N/A"}
                  </p>
                </div>

                <div className="rounded-lg bg-slate-50 p-4">
                  <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                    Columns
                  </p>

                  <p className="mt-1 text-lg font-semibold text-slate-900">
                    {dataset.column_count ?? "N/A"}
                  </p>
                </div>

                <div className="rounded-lg bg-slate-50 p-4">
                  <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                    Model
                  </p>

                  <p className="mt-1 truncate text-sm font-semibold text-slate-900">
                    {getModelName(dataset.model_id)}
                  </p>
                </div>

                <div className="rounded-lg bg-slate-50 p-4">
                  <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                    Created
                  </p>

                  <p className="mt-1 text-sm font-semibold text-slate-900">
                    {new Date(
                      dataset.created_at
                    ).toLocaleDateString()}
                  </p>
                </div>
              </div>

              <div className="mt-5 flex items-center justify-between border-t border-slate-100 pt-5">
                <div className="flex items-center gap-2 text-sm text-slate-500">
                  <Activity className="h-4 w-4" />
                  Dataset ID: {dataset.id}
                </div>

                <button
                  type="button"
                  onClick={() =>
                    handleDelete(dataset.id)
                  }
                  className="flex items-center gap-2 rounded-lg border border-red-200 px-4 py-2 text-sm font-medium text-red-600 hover:bg-red-50"
                >
                  <Trash2 className="h-4 w-4" />
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {showUpload && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 px-4">
          <div className="w-full max-w-2xl rounded-2xl bg-white shadow-2xl">
            <div className="border-b border-slate-200 px-6 py-5">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-2xl font-bold text-slate-900">
                    Upload Dataset
                  </h2>

                  <p className="mt-1 text-sm text-slate-500">
                    Add a baseline or incoming batch dataset.
                  </p>
                </div>

                <button
                  type="button"
                  onClick={() => {
                    if (!uploading) {
                      setShowUpload(false);
                      resetForm();
                    }
                  }}
                  className="text-2xl text-slate-400 hover:text-slate-700"
                >
                  ×
                </button>
              </div>
            </div>

            <form
              onSubmit={handleUpload}
              className="space-y-6 p-6"
            >
              <div>
                <label className="mb-2 block text-sm font-medium text-slate-700">
                  Dataset Name *
                </label>

                <input
                  type="text"
                  value={name}
                  onChange={(event) =>
                    setName(event.target.value)
                  }
                  placeholder="e.g. Customer Churn Baseline"
                  className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                />
              </div>

              <div>
                <label className="mb-2 block text-sm font-medium text-slate-700">
                  ML Model *
                </label>

                <select
                  value={modelId}
                  onChange={(event) =>
                    setModelId(event.target.value)
                  }
                  className="w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                >
                  <option value="">
                    Select an ML model
                  </option>

                  {models.map((model) => (
                    <option
                      key={model.id}
                      value={model.id}
                    >
                      {model.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="mb-2 block text-sm font-medium text-slate-700">
                  Dataset Type *
                </label>

                <select
                  value={datasetType}
                  onChange={(event) =>
                    setDatasetType(
                      event.target.value as
                        | "BASELINE"
                        | "BATCH"
                    )
                  }
                  className="w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                >
                  <option value="BASELINE">
                    Baseline
                  </option>

                  <option value="BATCH">
                    Batch
                  </option>
                </select>

                <p className="mt-2 text-xs text-slate-500">
                  A baseline establishes the reference
                  distribution. Batches are compared against
                  that baseline.
                </p>
              </div>

              <div>
                <label className="mb-2 block text-sm font-medium text-slate-700">
                  Dataset File *
                </label>

                <input
                  type="file"
                  accept=".csv,.xlsx,.xls"
                  onChange={(event) =>
                    setFile(
                      event.target.files?.[0] || null
                    )
                  }
                  className="block w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-sm"
                />

                <p className="mt-2 text-xs text-slate-500">
                  Supported formats: CSV, XLSX, XLS
                </p>
              </div>

              <div className="flex justify-end gap-3 border-t border-slate-200 pt-5">
                <button
                  type="button"
                  disabled={uploading}
                  onClick={() => {
                    setShowUpload(false);
                    resetForm();
                  }}
                  className="rounded-lg border border-slate-200 px-5 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  disabled={uploading}
                  className="flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  <Upload className="h-4 w-4" />

                  {uploading
                    ? "Uploading..."
                    : "Upload Dataset"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}