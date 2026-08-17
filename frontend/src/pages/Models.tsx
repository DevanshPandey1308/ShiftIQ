import { useEffect, useState } from "react";
import {
  Activity,
  BrainCircuit,
  Database,
  Loader2,
  Plus,
  RefreshCw,
  Trash2,
  Upload,
  X,
} from "lucide-react";

import { modelService } from "@/services/modelService";
import { baselineService } from "@/services/baselineService";
import type {
  MLModel,
  MLModelCreate,
} from "@/types/model";

type FormData = {
  name: string;
  description: string;
  problem_type: string;
  target_column: string;
  model_type: string;
};

const initialForm: FormData = {
  name: "",
  description: "",
  problem_type: "",
  target_column: "",
  model_type: "",
};

function getStatusClasses(status: string) {
  switch (status.toUpperCase()) {
    case "ACTIVE":
      return "bg-green-50 text-green-700 border-green-200";

    case "INACTIVE":
      return "bg-slate-100 text-slate-600 border-slate-200";

    case "FAILED":
      return "bg-red-50 text-red-700 border-red-200";

    default:
      return "bg-blue-50 text-blue-700 border-blue-200";
  }
}

export default function Models() {
  const [models, setModels] = useState<MLModel[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const [error, setError] = useState<string | null>(null);

  const [showCreateModal, setShowCreateModal] = useState(false);
  const [formData, setFormData] = useState<FormData>(initialForm);

  const [creating, setCreating] = useState(false);
  const [createError, setCreateError] = useState<string | null>(null);

  const [deletingId, setDeletingId] = useState<number | null>(null);

  const [showBaselineModal, setShowBaselineModal] =
  useState(false);

const [selectedModel, setSelectedModel] =
  useState<MLModel | null>(null);

const [baselineName, setBaselineName] =
  useState("");

const [baselineFile, setBaselineFile] =
  useState<File | null>(null);

const [uploadingBaseline, setUploadingBaseline] =
  useState(false);

const [baselineError, setBaselineError] =
  useState<string | null>(null);

const [baselineSuccess, setBaselineSuccess] =
  useState<string | null>(null);

  const loadModels = async (isRefresh = false) => {
    try {
      if (isRefresh) {
        setRefreshing(true);
      } else {
        setLoading(true);
      }

      setError(null);

      const data = await modelService.getAll();

      setModels(data);
    } catch (err) {
      console.error("Failed to load models:", err);

      setError(
        "Unable to load models. Please check your connection and try again."
      );
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadModels();
  }, []);

  const handleInputChange = (
    field: keyof FormData,
    value: string
  ) => {
    setFormData((previous) => ({
      ...previous,
      [field]: value,
    }));
  };

  const handleCreateModel = async (
    event: React.FormEvent<HTMLFormElement>
  ) => {
    event.preventDefault();

    setCreateError(null);

    const payload: MLModelCreate = {
      name: formData.name.trim(),
      description: formData.description.trim() || undefined,
      problem_type: formData.problem_type.trim(),
      target_column: formData.target_column.trim(),
      model_type: formData.model_type.trim(),
    };

    if (
      !payload.name ||
      !payload.problem_type ||
      !payload.target_column ||
      !payload.model_type
    ) {
      setCreateError(
        "Please fill in all required fields."
      );

      return;
    }

    try {
      setCreating(true);

      await modelService.create(payload);

      setFormData(initialForm);
      setShowCreateModal(false);

      await loadModels(true);
    } catch (err: any) {
      console.error("Failed to create model:", err);

      const message =
        err?.response?.data?.detail ||
        "Unable to register the model. Please try again.";

      setCreateError(message);
    } finally {
      setCreating(false);
    }
  };

  const handleUploadBaseline = async (
  event: React.FormEvent<HTMLFormElement>
) => {
  event.preventDefault();

  if (!selectedModel) {
    return;
  }

  if (!baselineName.trim()) {
    setBaselineError("Please enter a dataset name.");
    return;
  }

  if (!baselineFile) {
    setBaselineError("Please select a CSV or Excel file.");
    return;
  }

  const fileName = baselineFile.name.toLowerCase();

  if (!/\.(csv|xlsx|xls)$/.test(fileName)) {
    setBaselineError(
      "Please upload a CSV, XLSX, or XLS file."
    );
    return;
  }

  try {
    setUploadingBaseline(true);
    setBaselineError(null);
    setBaselineSuccess(null);

    await baselineService.uploadBaseline(
      baselineName.trim(),
      baselineFile,
      selectedModel.id
    );

    setBaselineSuccess(
      "Baseline dataset uploaded successfully."
    );

    setBaselineName("");
    setBaselineFile(null);

    setTimeout(() => {
      setShowBaselineModal(false);
      setBaselineSuccess(null);
    }, 1200);
  } catch (err: any) {
    console.error(
      "Failed to upload baseline:",
      err
    );

    const message =
      err?.response?.data?.detail ||
      "Unable to upload baseline dataset.";

    setBaselineError(message);
  } finally {
    setUploadingBaseline(false);
  }
};

  const handleDeleteModel = async (model: MLModel) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${model.name}"? This action cannot be undone.`
    );

    if (!confirmed) {
      return;
    }

    try {
      setDeletingId(model.id);
      setError(null);

      await modelService.delete(model.id);

      setModels((previous) =>
        previous.filter(
          (item) => item.id !== model.id
        )
      );
    } catch (err: any) {
      console.error("Failed to delete model:", err);

      const message =
        err?.response?.data?.detail ||
        "Unable to delete the model.";

      setError(message);
    } finally {
      setDeletingId(null);
    }
  };

  const openBaselineModal = (model: MLModel) => {
  setSelectedModel(model);
  setBaselineName("");
  setBaselineFile(null);
  setBaselineError(null);
  setBaselineSuccess(null);
  setShowBaselineModal(true);
};

const closeBaselineModal = () => {
  if (uploadingBaseline) {
    return;
  }

  setShowBaselineModal(false);
  setSelectedModel(null);
  setBaselineName("");
  setBaselineFile(null);
  setBaselineError(null);
  setBaselineSuccess(null);
};

  const closeCreateModal = () => {
    if (creating) {
      return;
    }

    setShowCreateModal(false);
    setFormData(initialForm);
    setCreateError(null);
  };

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <div className="flex items-center gap-3 text-slate-600">
          <Loader2 className="h-5 w-5 animate-spin" />
          <span>Loading models...</span>
        </div>
      </div>
    );
  }

  return (
    <>
      <div className="space-y-8">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight text-slate-900">
              Models
            </h1>

            <p className="mt-2 text-sm text-slate-500">
              Register and manage the machine learning models
              monitored by ShiftIQ.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => loadModels(true)}
              disabled={refreshing}
              className="inline-flex items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 shadow-sm transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
            >
              <RefreshCw
                className={`h-4 w-4 ${
                  refreshing ? "animate-spin" : ""
                }`}
              />

              Refresh
            </button>

            <button
              type="button"
              onClick={() => {
                setCreateError(null);
                setFormData(initialForm);
                setShowCreateModal(true);
              }}
              className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700"
            >
              <Plus className="h-4 w-4" />

              Register Model
            </button>
          </div>
        </div>

        {error && (
          <div className="flex items-start justify-between gap-4 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            <p>{error}</p>

            <button
              type="button"
              onClick={() => setError(null)}
              className="shrink-0 text-red-500 hover:text-red-700"
              aria-label="Dismiss error"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        )}

        {models.length === 0 ? (
          <div className="rounded-xl border border-dashed border-slate-300 bg-white px-6 py-16 text-center shadow-sm">
            <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-blue-50">
              <BrainCircuit className="h-7 w-7 text-blue-600" />
            </div>

            <h2 className="mt-5 text-lg font-semibold text-slate-900">
              No models registered
            </h2>

            <p className="mx-auto mt-2 max-w-md text-sm text-slate-500">
              Register your first machine learning model to
              start monitoring datasets and detecting data
              drift.
            </p>

            <button
              type="button"
              onClick={() => {
                setCreateError(null);
                setFormData(initialForm);
                setShowCreateModal(true);
              }}
              className="mt-6 inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-700"
            >
              <Plus className="h-4 w-4" />

              Register Your First Model
            </button>
          </div>
        ) : (
          <div className="grid gap-6 lg:grid-cols-2">
            {models.map((model) => (
              <div
                key={model.id}
                className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm transition hover:shadow-md"
              >
                <div className="flex items-start justify-between gap-4">
                  <div className="flex min-w-0 items-start gap-4">
                    <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-blue-50">
                      <BrainCircuit className="h-5 w-5 text-blue-600" />
                    </div>

                    <div className="min-w-0">
                      <h2 className="truncate text-lg font-semibold text-slate-900">
                        {model.name}
                      </h2>

                      <p className="mt-1 text-sm text-slate-500">
                        {model.description ||
                          "No description provided."}
                      </p>
                    </div>
                  </div>

                  <span
                    className={`shrink-0 rounded-full border px-2.5 py-1 text-xs font-semibold ${getStatusClasses(
                      model.status
                    )}`}
                  >
                    {model.status}
                  </span>
                </div>

                <div className="mt-6 grid grid-cols-2 gap-4">
                  <div className="rounded-lg bg-slate-50 p-4">
                    <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                      Problem Type
                    </p>

                    <p className="mt-1 text-sm font-semibold text-slate-800">
                      {model.problem_type}
                    </p>
                  </div>

                  <div className="rounded-lg bg-slate-50 p-4">
                    <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                      Model Type
                    </p>

                    <p className="mt-1 text-sm font-semibold text-slate-800">
                      {model.model_type}
                    </p>
                  </div>

                  <div className="rounded-lg bg-slate-50 p-4">
                    <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                      Target Column
                    </p>

                    <p className="mt-1 truncate text-sm font-semibold text-slate-800">
                      {model.target_column}
                    </p>
                  </div>

                  <div className="rounded-lg bg-slate-50 p-4">
                    <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                      Version
                    </p>

                    <p className="mt-1 text-sm font-semibold text-slate-800">
                      {model.version}
                    </p>
                  </div>
                </div>

                <div className="mt-5 border-t border-slate-100 pt-5">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div className="flex items-center gap-2 text-sm text-slate-500">
                      <Activity className="h-4 w-4" />

                      <span>{model.environment}</span>
                    </div>

                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => openBaselineModal(model)}
                        className="inline-flex items-center gap-2 rounded-lg border border-blue-200 px-3 py-2 text-sm font-medium text-blue-600 transition hover:bg-blue-50"
                      >
                        <Upload className="h-4 w-4" />
                        Upload Baseline
                      </button>

                      <button
                        type="button"
                        onClick={() => handleDeleteModel(model)}
                        disabled={deletingId === model.id}
                        className="inline-flex items-center gap-2 rounded-lg border border-red-200 px-3 py-2 text-sm font-medium text-red-600 transition hover:bg-red-50 disabled:cursor-not-allowed disabled:opacity-60"
                      >
                        {deletingId === model.id ? (
                          <Loader2 className="h-4 w-4 animate-spin" />
                        ) : (
                          <Trash2 className="h-4 w-4" />
                        )}

                        Delete
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {models.length > 0 && (
          <div className="flex items-center gap-3 rounded-lg border border-blue-100 bg-blue-50 px-4 py-3 text-sm text-blue-700">
            <Database className="h-4 w-4 shrink-0" />

            <p>
              {models.length === 1
                ? "1 model is currently registered."
                : `${models.length} models are currently registered.`}
            </p>
          </div>
        )}
      </div>

      {showCreateModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4">
          <div className="w-full max-w-2xl rounded-2xl bg-white shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-200 px-6 py-5">
              <div>
                <h2 className="text-xl font-semibold text-slate-900">
                  Register Model
                </h2>

                <p className="mt-1 text-sm text-slate-500">
                  Add a machine learning model to ShiftIQ.
                </p>
              </div>

              <button
                type="button"
                onClick={closeCreateModal}
                disabled={creating}
                className="rounded-lg p-2 text-slate-400 transition hover:bg-slate-100 hover:text-slate-600 disabled:cursor-not-allowed"
                aria-label="Close"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <form
              onSubmit={handleCreateModel}
              className="space-y-5 px-6 py-6"
            >
              {createError && (
                <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
                  {createError}
                </div>
              )}

              <div className="grid gap-5 sm:grid-cols-2">
                <div className="sm:col-span-2">
                  <label
                    htmlFor="model-name"
                    className="mb-2 block text-sm font-medium text-slate-700"
                  >
                    Model Name *
                  </label>

                  <input
                    id="model-name"
                    type="text"
                    value={formData.name}
                    onChange={(event) =>
                      handleInputChange(
                        "name",
                        event.target.value
                      )
                    }
                    placeholder="Customer Churn Model"
                    disabled={creating}
                    required
                    className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 disabled:bg-slate-50"
                  />
                </div>

                <div className="sm:col-span-2">
                  <label
                    htmlFor="model-description"
                    className="mb-2 block text-sm font-medium text-slate-700"
                  >
                    Description
                  </label>

                  <textarea
                    id="model-description"
                    value={formData.description}
                    onChange={(event) =>
                      handleInputChange(
                        "description",
                        event.target.value
                      )
                    }
                    placeholder="Predicts customer churn based on customer behavior."
                    rows={3}
                    disabled={creating}
                    className="w-full resize-none rounded-lg border border-slate-300 px-3 py-2.5 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 disabled:bg-slate-50"
                  />
                </div>

                <div>
                  <label
                    htmlFor="problem-type"
                    className="mb-2 block text-sm font-medium text-slate-700"
                  >
                    Problem Type *
                  </label>

                  <input
                    id="problem-type"
                    type="text"
                    value={formData.problem_type}
                    onChange={(event) =>
                      handleInputChange(
                        "problem_type",
                        event.target.value
                      )
                    }
                    placeholder="Classification"
                    disabled={creating}
                    required
                    className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 disabled:bg-slate-50"
                  />
                </div>

                <div>
                  <label
                    htmlFor="model-type"
                    className="mb-2 block text-sm font-medium text-slate-700"
                  >
                    Model Type *
                  </label>

                  <input
                    id="model-type"
                    type="text"
                    value={formData.model_type}
                    onChange={(event) =>
                      handleInputChange(
                        "model_type",
                        event.target.value
                      )
                    }
                    placeholder="XGBoost"
                    disabled={creating}
                    required
                    className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 disabled:bg-slate-50"
                  />
                </div>

                <div className="sm:col-span-2">
                  <label
                    htmlFor="target-column"
                    className="mb-2 block text-sm font-medium text-slate-700"
                  >
                    Target Column *
                  </label>

                  <input
                    id="target-column"
                    type="text"
                    value={formData.target_column}
                    onChange={(event) =>
                      handleInputChange(
                        "target_column",
                        event.target.value
                      )
                    }
                    placeholder="churn"
                    disabled={creating}
                    required
                    className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 disabled:bg-slate-50"
                  />
                </div>
              </div>

              <div className="flex justify-end gap-3 border-t border-slate-100 pt-5">
                <button
                  type="button"
                  onClick={closeCreateModal}
                  disabled={creating}
                  className="rounded-lg border border-slate-200 px-4 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  disabled={creating}
                  className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {creating && (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  )}

                  {creating
                    ? "Registering..."
                    : "Register Model"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
            {showBaselineModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4">
          <div className="w-full max-w-xl rounded-2xl bg-white shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-200 px-6 py-5">
              <div>
                <h2 className="text-xl font-semibold text-slate-900">
                  Upload Baseline Dataset
                </h2>

                <p className="mt-1 text-sm text-slate-500">
                  Upload the reference dataset used to monitor this model.
                </p>
              </div>

              <button
                type="button"
                onClick={closeBaselineModal}
                disabled={uploadingBaseline}
                className="rounded-lg p-2 text-slate-400 transition hover:bg-slate-100 hover:text-slate-600 disabled:cursor-not-allowed"
                aria-label="Close"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <form
              onSubmit={handleUploadBaseline}
              className="space-y-5 px-6 py-6"
            >
              {baselineError && (
                <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
                  {baselineError}
                </div>
              )}

              {baselineSuccess && (
                <div className="rounded-lg border border-green-200 bg-green-50 px-4 py-3 text-sm text-green-700">
                  {baselineSuccess}
                </div>
              )}

              {selectedModel && (
                <div className="rounded-lg bg-slate-50 px-4 py-3">
                  <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                    ML Model
                  </p>

                  <p className="mt-1 text-sm font-semibold text-slate-800">
                    {selectedModel.name}
                  </p>
                </div>
              )}

              <div>
                <label
                  htmlFor="baseline-name"
                  className="mb-2 block text-sm font-medium text-slate-700"
                >
                  Dataset Name *
                </label>

                <input
                  id="baseline-name"
                  type="text"
                  value={baselineName}
                  onChange={(event) =>
                    setBaselineName(event.target.value)
                  }
                  placeholder="Customer Churn Baseline"
                  disabled={uploadingBaseline}
                  required
                  className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 disabled:bg-slate-50"
                />
              </div>

              <div>
                <label
                  htmlFor="baseline-file"
                  className="mb-2 block text-sm font-medium text-slate-700"
                >
                  CSV or Excel File *
                </label>

                <input
                  id="baseline-file"
                  type="file"
                  accept=".csv,.xlsx,.xls"
                  onChange={(event) =>
                    setBaselineFile(
                      event.target.files?.[0] || null
                    )
                  }
                  disabled={uploadingBaseline}
                  required
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-700 outline-none transition file:mr-4 file:rounded-md file:border-0 file:bg-blue-50 file:px-3 file:py-2 file:text-sm file:font-medium file:text-blue-700 hover:file:bg-blue-100 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 disabled:bg-slate-50"
                />

                {baselineFile && (
                  <p className="mt-2 text-xs text-slate-500">
                    Selected: {baselineFile.name}
                  </p>
                )}
              </div>

              <div className="flex justify-end gap-3 border-t border-slate-100 pt-5">
                <button
                  type="button"
                  onClick={closeBaselineModal}
                  disabled={uploadingBaseline}
                  className="rounded-lg border border-slate-200 px-4 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  disabled={uploadingBaseline}
                  className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {uploadingBaseline && (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  )}

                  {uploadingBaseline
                    ? "Uploading..."
                    : "Upload Baseline"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
