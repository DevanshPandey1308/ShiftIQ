import { useEffect, useState } from "react";

import {
  Download,
  RefreshCw,
  TrendingDown,
  TrendingUp,
} from "lucide-react";

import { driftReportService } from "@/services/driftReportService";
import { datasetService } from "@/services/datasetService";
import { batchService } from "@/services/batchService";

import type {
  DriftReport,
  FeatureRanking,
  DriftReportSummary,
  DriftHistory,
  BatchComparison,
  AIReport,
} from "@/types/driftReport";

import type { Dataset } from "@/types/dataset";

export default function DriftReports() {
  const [reports, setReports] = useState<DriftReport[]>([]);
  const [datasets, setDatasets] = useState<Dataset[]>([]);

  const [selectedReport, setSelectedReport] =
    useState<DriftReport | null>(null);

  const [features, setFeatures] =
    useState<FeatureRanking[]>([]);

  const [summary, setSummary] =
    useState<DriftReportSummary | null>(null);

  const [history, setHistory] =
    useState<DriftHistory | null>(null);

  const [comparison, setComparison] =
    useState<BatchComparison | null>(null);

  const [aiReport, setAIReport] = useState<AIReport | null>(null);
  const [loadingAIReport, setLoadingAIReport] = useState(false);
  const [aiReportError, setAIReportError] = useState("");

  const [compareA, setCompareA] = useState("");
  const [compareB, setCompareB] = useState("");

  const [loading, setLoading] = useState(true);
  const [loadingDetails, setLoadingDetails] =
    useState(false);

  const [error, setError] = useState("");

  useEffect(() => {
    async function initialize() {
      const datasetList = await loadDatasets();
      await loadReports(datasetList);
    }

    initialize();
  }, []);

  async function loadReports(datasetList: Dataset[] = datasets) {
    try {
      setLoading(true);
      setError("");

      const data = await driftReportService.getAll();

      setReports(data);

      if (data.length > 0) {
        await loadReportDetails(data[0], datasetList);
      } else {
        setSelectedReport(null);
        setFeatures([]);
        setSummary(null);
        setHistory(null);
        setComparison(null);
      }
    } catch (err) {
      console.error(err);
      setError("Unable to load drift reports.");
    } finally {
      setLoading(false);
    }
  }

  async function loadDatasets(): Promise<Dataset[]> {
    try {
      const data = await datasetService.getAll();
      setDatasets(data);
      return data;
    } catch (err) {
      console.error("Unable to load datasets:", err);
      return [];
    }
  }

  async function loadReportDetails(
    report: DriftReport,
    datasetList: Dataset[] = datasets
  ) {
    try {
      setLoadingDetails(true);
      setSelectedReport(report);
      setComparison(null);
      setAIReport(null);
      setAIReportError("");

      const [
        featureData,
        summaryData,
      ] = await Promise.all([
        driftReportService.getFeatures(report.batch_id),
        driftReportService.getSummary(report.batch_id),
      ]);

      setFeatures(featureData);
      setSummary(summaryData);

      try {
        const batch = await batchService.getById(
          report.batch_id
        );

        const batchDataset = datasetList.find(
          (dataset) => dataset.id === batch.dataset_id
        );

        if (
          !batchDataset ||
          batchDataset.model_id === null
        ) {
          setHistory(null);
          return;
        }

        const baseline = datasetList.find(
          (dataset) =>
            dataset.dataset_type === "BASELINE" &&
            dataset.model_id === batchDataset.model_id
        );

        if (!baseline) {
          setHistory(null);
          return;
        }

        const historyData =
          await driftReportService.getHistory(
            baseline.id
          );

        setHistory(historyData);
      } catch (err) {
        console.error("Unable to load drift history:", err);
        setHistory(null);
      }
    } catch (err) {
      console.error(err);
      setFeatures([]);
      setSummary(null);
    } finally {
      setLoadingDetails(false);
    }
  }

  async function handleCompare() {
    if (!compareA || !compareB) {
      return;
    }

    if (compareA === compareB) {
      setError("Select two different batches.");
      return;
    }

    try {
      setError("");

      const result =
        await driftReportService.compare(
          Number(compareA),
          Number(compareB)
        );

      setComparison(result);
    } catch (err) {
      console.error(err);
      setError("Unable to compare the selected batches.");
    }
  }

  async function downloadReport(
    type: "json" | "csv"
  ) {
    if (!selectedReport) {
      return;
    }

    try {
      const blob =
        type === "json"
          ? await driftReportService.downloadJSON(
              selectedReport.batch_id
            )
          : await driftReportService.downloadCSV(
              selectedReport.batch_id
            );

      const url = window.URL.createObjectURL(blob);

      const link = document.createElement("a");

      link.href = url;

      link.download =
        type === "json"
          ? `drift_report_batch_${selectedReport.batch_id}.json`
          : `drift_report_batch_${selectedReport.batch_id}.csv`;

      document.body.appendChild(link);

      link.click();

      link.remove();

      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error(err);
      setError(`Unable to download ${type.toUpperCase()} report.`);
    }
  }

  async function generateAIReport() {
    if (!selectedReport) {
      return;
    }

    try {
      setLoadingAIReport(true);
      setAIReportError("");
      setAIReport(await driftReportService.getAIReport(selectedReport.batch_id));
    } catch (err: any) {
      setAIReport(null);
      setAIReportError(
        err?.response?.data?.detail || "Unable to generate the AI report."
      );
    } finally {
      setLoadingAIReport(false);
    }
  }

  function getSeverity(score: number) {
    if (score >= 90) return "NONE";
    if (score >= 70) return "LOW";
    if (score >= 40) return "MEDIUM";
    return "HIGH";
  }

  function getSeverityClass(
    severity: string
  ) {
    switch (severity.toUpperCase()) {
      case "HIGH":
        return "bg-red-100 text-red-700";

      case "MEDIUM":
        return "bg-orange-100 text-orange-700";

      case "LOW":
        return "bg-yellow-100 text-yellow-700";

      default:
        return "bg-green-100 text-green-700";
    }
  }

  function formatDate(date: string | null) {
    if (!date) return "N/A";

    return new Date(date).toLocaleString();
  }

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <div className="flex items-center gap-3 text-slate-600">
          <RefreshCw className="h-5 w-5 animate-spin" />
          Loading drift reports...
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">

      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-slate-900">
            Drift Reports
          </h1>

          <p className="mt-1 text-slate-500">
            Analyze data drift detected across your model batches.
          </p>
        </div>

        {/* FIX 2: wrap in an arrow function so the click event isn't
            passed in as the `datasetList` argument of loadReports */}
        <button
          onClick={() => loadReports()}
          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50"
        >
          <RefreshCw className="h-4 w-4" />
          Refresh
        </button>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {reports.length === 0 ? (
        <div className="rounded-xl border border-slate-200 bg-white p-12 text-center">
          <h2 className="text-lg font-semibold text-slate-800">
            No drift reports yet
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Process a batch against a baseline dataset to generate a drift report.
          </p>
        </div>
      ) : (
        // FIX 1: the two top-level <div> blocks below are now wrapped
        // in a fragment. Previously they were adjacent JSX siblings
        // with no common parent, which is a compile error.
        <>
          <div className="grid gap-4 md:grid-cols-3">

            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
              <p className="text-sm font-medium text-slate-500">
                Total Reports
              </p>

              <p className="mt-2 text-3xl font-bold text-slate-900">
                {reports.length}
              </p>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
              <p className="text-sm font-medium text-slate-500">
                Current Health Score
              </p>

              <p className="mt-2 text-3xl font-bold text-slate-900">
                {selectedReport
                  ? selectedReport.health_score.toFixed(1)
                  : "—"}
              </p>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
              <p className="text-sm font-medium text-slate-500">
                Severity
              </p>

              {selectedReport && (
                <span
                  className={`mt-3 inline-block rounded-full px-3 py-1 text-sm font-semibold ${getSeverityClass(
                    getSeverity(
                      selectedReport.health_score
                    )
                  )}`}
                >
                  {getSeverity(
                    selectedReport.health_score
                  )}
                </span>
              )}
            </div>

          </div>

          <div className="grid gap-6 lg:grid-cols-[300px_1fr]">

            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">

              <h2 className="mb-4 text-lg font-semibold text-slate-900">
                Reports
              </h2>

              <div className="space-y-2">

                {reports.map((report) => {
                  const severity =
                    getSeverity(report.health_score);

                  const active =
                    selectedReport?.id === report.id;

                  return (
                    <button
                      key={report.id}
                      onClick={() =>
                        loadReportDetails(report)
                      }
                      className={`w-full rounded-lg border p-4 text-left ${
                        active
                          ? "border-blue-500 bg-blue-50"
                          : "border-slate-200 hover:bg-slate-50"
                      }`}
                    >

                      <div className="flex items-center justify-between">

                        <span className="font-semibold text-slate-800">
                          Batch #{report.batch_id}
                        </span>

                        <span
                          className={`rounded-full px-2 py-1 text-xs font-semibold ${getSeverityClass(
                            severity
                          )}`}
                        >
                          {severity}
                        </span>

                      </div>

                      <p className="mt-2 text-sm text-slate-500">
                        Health: {report.health_score.toFixed(1)}
                      </p>

                      <p className="mt-1 text-xs text-slate-400">
                        {formatDate(report.created_at)}
                      </p>

                    </button>
                  );
                })}

              </div>

            </div>

            {selectedReport && (
              <div className="space-y-6">

                <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

                  <div className="flex flex-col gap-5 md:flex-row md:items-center md:justify-between">

                    <div>
                      <h2 className="text-xl font-bold text-slate-900">
                        Batch #{selectedReport.batch_id}
                      </h2>

                      <p className="mt-1 text-sm text-slate-500">
                        Generated {formatDate(selectedReport.created_at)}
                      </p>

                      {summary && (
                        <p className="mt-2 text-sm text-slate-500">
                          Status:{" "}
                          <span className="font-semibold text-slate-700">
                            {summary.status}
                          </span>
                        </p>
                      )}
                    </div>

                    <div className="flex flex-wrap gap-2">

                      <button
                        onClick={() =>
                          downloadReport("json")
                        }
                        className="flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
                      >
                        <Download className="h-4 w-4" />
                        JSON
                      </button>

                      <button
                        onClick={() =>
                          downloadReport("csv")
                        }
                        className="flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
                      >
                        <Download className="h-4 w-4" />
                        CSV
                      </button>

                      <button
                        onClick={generateAIReport}
                        disabled={loadingAIReport}
                        className="flex items-center gap-2 rounded-lg bg-blue-600 px-3 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
                      >
                        {loadingAIReport ? "Generating..." : "AI Report"}
                      </button>

                    </div>

                  </div>

                  <div className="mt-5 grid gap-4 md:grid-cols-3">

                    <div className="rounded-lg bg-slate-50 p-4">
                      <p className="text-xs uppercase tracking-wide text-slate-400">
                        Health Score
                      </p>

                      <p className="mt-1 text-3xl font-bold text-slate-900">
                        {selectedReport.health_score.toFixed(1)}
                      </p>
                    </div>

                    <div className="rounded-lg bg-slate-50 p-4">
                      <p className="text-xs uppercase tracking-wide text-slate-400">
                        Severity
                      </p>

                      <span
                        className={`mt-2 inline-block rounded-full px-3 py-1 text-sm font-semibold ${getSeverityClass(
                          getSeverity(
                            selectedReport.health_score
                          )
                        )}`}
                      >
                        {getSeverity(
                          selectedReport.health_score
                        )}
                      </span>
                    </div>

                    <div className="rounded-lg bg-slate-50 p-4">
                      <p className="text-xs uppercase tracking-wide text-slate-400">
                        Processing
                      </p>

                      <p className="mt-1 text-sm font-semibold text-slate-700">
                        {summary?.processing_completed_at
                          ? formatDate(
                              summary.processing_completed_at
                            )
                          : "N/A"}
                      </p>
                    </div>

                  </div>

                </div>

                <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

                  <div className="flex items-start justify-between gap-4">
                    <div>
                      <h2 className="text-xl font-bold text-slate-900">
                        AI-Generated Plain English Report
                      </h2>
                      <p className="mt-1 text-sm text-slate-500">
                        A business-readable explanation based on this batch's stored drift statistics.
                      </p>
                    </div>
                    {aiReport && (
                      <span className="shrink-0 rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">
                        {aiReport.model}
                      </span>
                    )}
                  </div>

                  {aiReportError && (
                    <p className="mt-4 rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800">
                      {aiReportError}
                    </p>
                  )}

                  {aiReport ? (
                    <p className="mt-4 whitespace-pre-wrap text-sm leading-6 text-slate-700">
                      {aiReport.report}
                    </p>
                  ) : !aiReportError && (
                    <p className="mt-4 text-sm text-slate-500">
                      Select “AI Report” to generate an explanation for this drift report.
                    </p>
                  )}

                </div>

                <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

                  <div className="mb-5">
                    <h2 className="text-xl font-bold text-slate-900">
                      Feature Drift
                    </h2>

                    <p className="mt-1 text-sm text-slate-500">
                      Features ranked by detected drift.
                    </p>
                  </div>

                  {loadingDetails ? (
                    <div className="py-10 text-center text-slate-500">
                      Loading feature analysis...
                    </div>
                  ) : features.length === 0 ? (
                    <div className="py-10 text-center text-slate-500">
                      No feature ranking available.
                    </div>
                  ) : (
                    <div className="overflow-x-auto">

                      <table className="w-full text-left text-sm">

                        <thead>
                          <tr className="border-b border-slate-200 text-slate-500">
                            <th className="px-4 py-3">Feature</th>
                            <th className="px-4 py-3">PSI</th>
                            <th className="px-4 py-3">KS Drift</th>
                            <th className="px-4 py-3">JS Divergence</th>
                            <th className="px-4 py-3">Severity</th>
                          </tr>
                        </thead>

                        <tbody>

                          {features.map((feature) => (
                            <tr
                              key={feature.feature}
                              className="border-b border-slate-100"
                            >

                              <td className="px-4 py-3 font-medium text-slate-800">
                                {feature.feature}
                              </td>

                              <td className="px-4 py-3 text-slate-600">
                                {feature.psi?.toFixed(4)}
                              </td>

                              <td className="px-4 py-3">
                                {feature.ks_drift ? (
                                  <span className="font-semibold text-red-600">
                                    Detected
                                  </span>
                                ) : (
                                  <span className="font-semibold text-green-600">
                                    None
                                  </span>
                                )}
                              </td>

                              <td className="px-4 py-3 text-slate-600">
                                {feature.js_divergence?.toFixed(4)}
                              </td>

                              <td className="px-4 py-3">
                                <span
                                  className={`rounded-full px-2 py-1 text-xs font-semibold ${getSeverityClass(
                                    feature.severity
                                  )}`}
                                >
                                  {feature.severity}
                                </span>
                              </td>

                            </tr>
                          ))}

                        </tbody>

                      </table>

                    </div>
                  )}

                </div>

                <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

                  <h2 className="text-xl font-bold text-slate-900">
                    Statistical Analysis
                  </h2>

                  <div className="mt-5 grid gap-4 md:grid-cols-2">

                    <div className="rounded-lg bg-slate-50 p-4">
                      <p className="text-sm font-semibold text-slate-700">
                        PSI Results
                      </p>

                      <p className="mt-3 text-2xl font-bold text-slate-900">
                        {Object.keys(
                          selectedReport.psi_results || {}
                        ).length}
                      </p>

                      <p className="text-xs text-slate-500">
                        features analyzed
                      </p>
                    </div>

                    <div className="rounded-lg bg-slate-50 p-4">
                      <p className="text-sm font-semibold text-slate-700">
                        KS Test
                      </p>

                      <p className="mt-3 text-2xl font-bold text-slate-900">
                        {Object.keys(
                          selectedReport.ks_results || {}
                        ).length}
                      </p>

                      <p className="text-xs text-slate-500">
                        features analyzed
                      </p>
                    </div>

                    <div className="rounded-lg bg-slate-50 p-4">
                      <p className="text-sm font-semibold text-slate-700">
                        Chi-Square
                      </p>

                      <p className="mt-3 text-2xl font-bold text-slate-900">
                        {Object.keys(
                          selectedReport.chi_square_results || {}
                        ).length}
                      </p>

                      <p className="text-xs text-slate-500">
                        features analyzed
                      </p>
                    </div>

                    <div className="rounded-lg bg-slate-50 p-4">
                      <p className="text-sm font-semibold text-slate-700">
                        JS Divergence
                      </p>

                      <p className="mt-3 text-2xl font-bold text-slate-900">
                        {Object.keys(
                          selectedReport.js_results || {}
                        ).length}
                      </p>

                      <p className="text-xs text-slate-500">
                        features analyzed
                      </p>
                    </div>

                  </div>

                </div>

                <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

                  <h2 className="text-xl font-bold text-slate-900">
                    Missing Value Drift
                  </h2>

                  {selectedReport.missing_value_drift ? (
                    <pre className="mt-4 overflow-x-auto rounded-lg bg-slate-50 p-4 text-xs text-slate-700">
                      {JSON.stringify(
                        selectedReport.missing_value_drift,
                        null,
                        2
                      )}
                    </pre>
                  ) : (
                    <p className="mt-3 text-sm text-slate-500">
                      No missing-value drift data available.
                    </p>
                  )}

                </div>

                <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

                  <h2 className="text-xl font-bold text-slate-900">
                    Compare Batches
                  </h2>

                  <div className="mt-4 grid gap-4 md:grid-cols-3">

                    <select
                      value={compareA}
                      onChange={(e) =>
                        setCompareA(e.target.value)
                      }
                      className="rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm"
                    >
                      <option value="">
                        Select Batch A
                      </option>

                      {reports.map((report) => (
                        <option
                          key={report.batch_id}
                          value={report.batch_id}
                        >
                          Batch #{report.batch_id}
                        </option>
                      ))}
                    </select>

                    <select
                      value={compareB}
                      onChange={(e) =>
                        setCompareB(e.target.value)
                      }
                      className="rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm"
                    >
                      <option value="">
                        Select Batch B
                      </option>

                      {reports.map((report) => (
                        <option
                          key={report.batch_id}
                          value={report.batch_id}
                        >
                          Batch #{report.batch_id}
                        </option>
                      ))}
                    </select>

                    <button
                      onClick={handleCompare}
                      disabled={
                        !compareA ||
                        !compareB ||
                        compareA === compareB
                      }
                      className="rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
                    >
                      Compare
                    </button>

                  </div>

                  {comparison && (
                    <div className="mt-5 rounded-lg bg-slate-50 p-5">

                      <div className="grid gap-4 md:grid-cols-3">

                        <div>
                          <p className="text-xs text-slate-500">
                            Batch A
                          </p>

                          <p className="text-xl font-bold">
                            #{comparison.batch_a_id}
                          </p>

                          <p className="text-sm text-slate-500">
                            Health: {comparison.health_score_a}
                          </p>
                        </div>

                        <div>
                          <p className="text-xs text-slate-500">
                            Batch B
                          </p>

                          <p className="text-xl font-bold">
                            #{comparison.batch_b_id}
                          </p>

                          <p className="text-sm text-slate-500">
                            Health: {comparison.health_score_b}
                          </p>
                        </div>

                        <div>
                          <p className="text-xs text-slate-500">
                            Health Change
                          </p>

                          <div className="mt-1 flex items-center gap-2">

                            {comparison.health_score_change >= 0 ? (
                              <TrendingUp className="h-5 w-5 text-green-600" />
                            ) : (
                              <TrendingDown className="h-5 w-5 text-red-600" />
                            )}

                            <span className="text-xl font-bold">
                              {comparison.health_score_change}
                            </span>

                          </div>

                          <p className="text-sm text-slate-500">
                            {comparison.health_trend}
                          </p>
                        </div>

                      </div>

                    </div>
                  )}

                </div>

                <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

                  <h2 className="text-xl font-bold text-slate-900">
                    Drift History
                  </h2>

                  <p className="mt-1 text-sm text-slate-500">
                    Historical health scores for this model.
                  </p>

                  {history && history.history.length > 0 ? (
                    <div className="mt-5 overflow-x-auto">
                      <table className="w-full text-left text-sm">
                        <thead>
                          <tr className="border-b border-slate-200 text-slate-500">
                            <th className="px-4 py-3">Batch</th>
                            <th className="px-4 py-3">Dataset</th>
                            <th className="px-4 py-3">Health</th>
                            <th className="px-4 py-3">Severity</th>
                            <th className="px-4 py-3">Processed</th>
                          </tr>
                        </thead>
                        <tbody>
                          {history.history.map((item) => (
                            <tr
                              key={item.batch_id}
                              className="border-b border-slate-100"
                            >
                              <td className="px-4 py-3 font-medium">
                                #{item.batch_id}
                              </td>
                              <td className="px-4 py-3">
                                {item.dataset_name}
                              </td>
                              <td className="px-4 py-3">
                                {item.health_score.toFixed(1)}
                              </td>
                              <td className="px-4 py-3">
                                <span
                                  className={`rounded-full px-2 py-1 text-xs font-semibold ${getSeverityClass(
                                    item.severity
                                  )}`}
                                >
                                  {item.severity}
                                </span>
                              </td>
                              <td className="px-4 py-3 text-slate-500">
                                {formatDate(item.processed_at)}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  ) : (
                    <div className="mt-5 rounded-lg bg-slate-50 p-6 text-center">
                      <p className="text-sm text-slate-500">
                        No drift history available yet. Process at least one batch against a baseline dataset to populate history.
                      </p>
                    </div>
                  )}

                </div>

              </div>
            )}
          </div>
        </>
      )}

    </div>
  );
}
