# ShiftIQ

**ShiftIQ is an API-first ML data-reliability platform that monitors incoming production data for distribution drift, helping teams detect and prevent the silent degradation of deployed ML systems.** It compares production batches with a registered baseline, detects distribution changes across features, ranks their severity, produces a health score, and makes the result available through reports, alerts, webhooks, and an operational dashboard.

The failure mode it addresses is quiet but consequential: a model can keep serving predictions while the data reaching it no longer resembles the data used to train or validate it. Feature distributions move, categories change, missingness increases, and model quality can decay long before an ordinary service-health check notices. ShiftIQ turns that blind spot into a repeatable workflow:

`Detect → Diagnose → Explain → Alert → Track`

> ShiftIQ is submitted to the Razorpay AI Buildathon Open Track as a general-purpose ML and data reliability system—not a payments-specific product.

## Why ShiftIQ?

Conventional monitoring can show healthy infrastructure while the data feeding an ML model has already changed. ShiftIQ monitors that distribution layer and turns multiple statistical signals into feature-level findings, severity classes, an overall health score, human-readable AI interpretation, historical evidence, and actionable alerts or webhooks. The value is the operational loop around the tests—not any single metric in isolation.

## What it does

- Registers ML models and manages owner-scoped baseline datasets.
- Accepts CSV and Excel baseline and incoming batch files, profiles them, and stores objects in S3-compatible storage (MinIO locally).
- Queues batch analysis through Celery and Redis so ingestion does not block on statistical processing.
- Compares numeric and categorical features with PSI, KS, chi-square, Jensen–Shannon divergence, and missing-value drift analysis.
- Ranks features as **None**, **Minor**, **Moderate**, or **Critical**, then produces an overall 0–100 health score.
- Persists drift reports, feature summaries, alerts, AI insights, and historical comparisons in PostgreSQL.
- Delivers moderate/critical feature findings to owner-scoped webhooks and exposes JSON/CSV report exports.
- Provides dashboard APIs and a React dashboard for models, datasets, batches, reports, alerts, and webhooks.
- Exposes Prometheus batch-processing metrics and ships a provisioned Grafana dashboard.

## Application Showcase

### Monitoring Dashboard

A central view of registered models, batch activity, health trends, and recent drift alerts.

![ShiftIQ monitoring dashboard with model, batch, report, health trend, and alert summaries](docs/screenshots/dashboard.png)

### Feature-Level Drift & Statistical Analysis

Quantifies feature-level distribution shifts using PSI, Kolmogorov-Smirnov tests, Jensen-Shannon divergence, and Chi-Square tests, with severity-based drift classification.

![ShiftIQ feature-level drift table with PSI, KS drift, Jensen-Shannon divergence, severity classifications, and statistical analysis summaries](docs/screenshots/drift-analysis.png)

### AI-Powered Drift Insights

Uses a locally hosted LLM to translate statistical drift results into plain-English explanations, highlighting affected features and potential business impact.

![ShiftIQ drift report with a locally hosted LLM-generated plain-English explanation and potential business impact](docs/screenshots/ai-insights.png)

### Drift Alert Log

Review generated drift alerts by severity, affected feature, batch, and status.

![ShiftIQ drift alert log showing severity levels, affected features, batches, and alert status](docs/screenshots/alerts.png)

## Architecture

```mermaid
flowchart LR
    UI[React + TypeScript dashboard] --> API[FastAPI API]
    API --> DB[(PostgreSQL via SQLAlchemy/Alembic)]
    API --> S3[MinIO / S3-compatible object storage]
    API --> Q[Redis broker]
    Q --> W[Celery worker]
    Beat[Celery Beat] --> Q
    W --> Engine[Drift engine + profiler]
    Engine --> DB
    Engine --> AI[AI report layer\nOpenAI or Ollama]
    Engine --> Hook[Alerts + webhooks]
    API --> Metrics[FastAPI /metrics/prometheus]
    Prom[Prometheus] -. scrapes .-> Metrics
    Prom --> Grafana[Grafana]
```

The API owns authentication, ingestion, report retrieval, and dashboard data. Uploaded files are stored outside the database; PostgreSQL stores the metadata, profiles, jobs, reports, alerts, and ownership relationships. The worker loads a baseline and batch from object storage, runs the deterministic analysis, and persists the result. Celery Beat can dispatch pending batch jobs on a configurable schedule when automatic checks are enabled.

## Detection and scoring

ShiftIQ does not rely on a single statistic.

| Method | Applied to | Contribution |
| --- | --- | --- |
| Population Stability Index (PSI) | Numeric features | Measures how bucketed population proportions move. Results are classified as Stable (< 0.1), Minor Drift (0.1–0.2), or Major Drift (> 0.2). |
| Kolmogorov–Smirnov test | Numeric features | Tests whether two samples plausibly come from the same distribution; drift is detected at `p < 0.05`. |
| Chi-square test | Categorical features | Detects changes in category frequencies at `p < 0.05`. |
| Jensen–Shannon divergence | Numeric and categorical features | A symmetric distribution-distance signal over shared histograms or category frequencies. |
| Missing-value drift | All profiled features | Captures changes in completeness that distribution tests alone can miss. |

Feature ranking combines PSI, KS/chi-square detection, and JS divergence: PSI at 0.10/0.25 and JS at 0.10/0.20 add increasing severity weight, while a positive KS or chi-square result also contributes. The resulting score maps to None, Minor, Moderate, or Critical. The overall health score aggregates method-level penalties, including missing-value drift; the report-level severity is **None** at 90+, **Minor** at 70–89, **Moderate** at 40–69, and **Critical** below 40.

## End-to-end workflow

1. A user registers a model and uploads a baseline dataset.
2. ShiftIQ profiles the baseline and stores the source file and profile data.
3. A new batch is uploaded against that baseline; the API returns `202 Accepted` and records a pending processing job.
4. Celery loads the files, validates that their schemas match, profiles the batch, and runs the drift engine.
5. The worker stores the metrics, health score, feature ranking, and an AI insight. Moderate and critical features create alert records.
6. Active webhooks receive a per-feature payload for those findings. Reports, historical trends, comparisons, and exports are then available through the API and dashboard.

## AI interpretation—bounded by the statistics

Statistical code performs the detection; an LLM does not decide whether drift exists. For every processed batch, ShiftIQ records a deterministic, health-score-based insight and recommendation. It can also generate an on-demand natural-language report from the persisted health score and per-feature PSI, KS, chi-square, JS, and missingness results.

The report prompt explicitly instructs the model to use only those structured statistics, describe severity and likely impact, and avoid inventing data or claiming causation. Configure `AI_REPORT_PROVIDER=openai` with `OPENAI_MODEL` (default: `gpt-4.1-mini`) and an API key, or `AI_REPORT_PROVIDER=ollama` with `OLLAMA_BASE_URL` and `OLLAMA_MODEL` (default: `llama3.2:1b`) for a local provider. The generated on-demand report is returned to the caller; it is not persisted.

## Technology

| Area | Implementation |
| --- | --- |
| API and auth | FastAPI, JWT, API keys, Pydantic |
| Persistence | PostgreSQL, SQLAlchemy, Alembic |
| Background work | Celery, Redis, Celery Beat |
| File storage | MinIO locally; S3-compatible storage abstraction |
| Analysis | pandas, NumPy, SciPy, custom PSI/JS and ranking logic |
| AI reports | OpenAI Chat Completions API or Ollama |
| Dashboard | React, TypeScript, Vite, Recharts |
| Observability | Prometheus, Grafana |
| Local infrastructure | Docker Compose |

## Project layout

```text
app/
  routers/       FastAPI endpoint groups
  services/      ingestion, processing, reports, alerts, storage, AI
  tasks/         Celery tasks and scheduled dispatch
  utils/         profiling, drift metrics, ranking, tabular handling
  models/        SQLAlchemy entities
  schemas/       API contracts
alembic/         database migrations
frontend/        Vite React dashboard
docker/          migration and Prometheus configuration
observability/   Grafana provisioning and dashboard
tests/           drift, report, storage, scheduling, and observability tests
```

## Quick start

### Prerequisites

Docker Desktop with Compose is the recommended way to run the backend stack. To run the dashboard, install a current Node.js runtime separately.

1. Copy `.env.example` to `.env` and supply the required PostgreSQL, MinIO, JWT, bucket, and Grafana credentials. Leave `OPENAI_API_KEY` blank unless using OpenAI; alternatively configure Ollama.
2. Start the infrastructure, migrations, API, workers, Prometheus, and Grafana:

   ```bash
   docker compose up --build
   ```

3. In another terminal, start the frontend:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

The API is available at `http://localhost:8000`, with interactive OpenAPI documentation at `http://localhost:8000/docs`. The Vite frontend runs at `http://localhost:5173`; MinIO's console is at `http://localhost:9001`, Prometheus at `http://localhost:9090`, and Grafana at `http://localhost:3000`.

## API at a glance

All application resources are owner-scoped; authenticate before using protected endpoints. FastAPI’s `/docs` is the source of parameter-level contracts.

| Area | Selected endpoints |
| --- | --- |
| Authentication | `POST /auth/register`, `POST /auth/login`, `POST /auth/api-key`, `GET /auth/me` |
| Models and baselines | `/models`, `POST /baselines/upload`, `GET /baselines` |
| Ingestion and status | `POST /batches/upload`, `GET /batches/{batch_id}/status`, `/datasets` |
| Reports and history | `/reports/{batch_id}`, `/reports/{batch_id}/features`, `/reports/{batch_id}/ai`, `/reports/history/{baseline_id}`, `/reports/compare` |
| Alerts and delivery | `GET /alerts/log`, `/alerts/webhooks` |
| Exports | `GET /export/{batch_id}/json`, `GET /export/{batch_id}/csv` |
| Operations | `GET /health/`, `GET /metrics/`, `GET /metrics/prometheus` |

## Observability and testing

Prometheus scrapes the public `/metrics/prometheus` endpoint every 15 seconds. The supplied Grafana provisioning includes a ShiftIQ dashboard for batch-processing attempts, successes, failures, in-progress jobs, processing duration, and observed drift health scores. This is operational visibility into the monitor itself—not a claim of a full observability platform.

The test suite covers drift calculations, AI-report contracts, report contracts, storage behavior, scheduled auto-check dispatch, Prometheus metrics, Docker runtime configuration, and Phase 1 processing behavior. Run it with:

```bash
pytest
```

