"""Low-cardinality Prometheus metrics for Phase 1 batch processing."""

import os
from time import perf_counter

from app.core.config import settings

# prometheus_client reads this environment variable when metric instances are
# created. In production, configure a shared writable directory before the API
# and Celery worker processes start.
if settings.PROMETHEUS_MULTIPROC_DIR:
    os.environ.setdefault("PROMETHEUS_MULTIPROC_DIR", settings.PROMETHEUS_MULTIPROC_DIR)

from prometheus_client import (  # noqa: E402
    CONTENT_TYPE_LATEST,
    Counter,
    Gauge,
    Histogram,
    REGISTRY,
    CollectorRegistry,
    generate_latest,
    multiprocess,
)


BATCH_PROCESSING_ATTEMPTS = Counter(
    "shiftiq_batch_processing_attempts",
    "Total batch processing attempts.",
)
BATCH_PROCESSING_SUCCESSES = Counter(
    "shiftiq_batch_processing_successes",
    "Total successfully completed batch processing attempts.",
)
BATCH_PROCESSING_FAILURES = Counter(
    "shiftiq_batch_processing_failures",
    "Total failed batch processing attempts.",
)
BATCH_PROCESSING_DURATION = Histogram(
    "shiftiq_batch_processing_duration_seconds",
    "End-to-end duration of a batch processing attempt in seconds.",
    buckets=(1, 5, 15, 30, 60, 120, 300, 600, float("inf")),
)
BATCH_PROCESSING_JOBS = Gauge(
    "shiftiq_batch_processing_jobs",
    "Number of batch jobs currently being processed.",
    multiprocess_mode="livesum",
)
DRIFT_HEALTH_SCORE = Histogram(
    "shiftiq_drift_health_score",
    "Observed deterministic drift health scores, from 0 to 100.",
    buckets=(0, 20, 40, 70, 90, 100, float("inf")),
)


def start_batch_processing() -> float:
    BATCH_PROCESSING_ATTEMPTS.inc()
    BATCH_PROCESSING_JOBS.inc()
    return perf_counter()


def complete_batch_processing(started_at: float, health_score: float | None) -> None:
    BATCH_PROCESSING_SUCCESSES.inc()
    BATCH_PROCESSING_DURATION.observe(perf_counter() - started_at)
    BATCH_PROCESSING_JOBS.dec()
    if health_score is not None:
        DRIFT_HEALTH_SCORE.observe(health_score)


def fail_batch_processing(started_at: float) -> None:
    BATCH_PROCESSING_FAILURES.inc()
    BATCH_PROCESSING_DURATION.observe(perf_counter() - started_at)
    BATCH_PROCESSING_JOBS.dec()


def render_prometheus_metrics() -> tuple[bytes, str]:
    if settings.PROMETHEUS_MULTIPROC_DIR:
        registry = CollectorRegistry()
        multiprocess.MultiProcessCollector(registry)
    else:
        registry = REGISTRY
    return generate_latest(registry), CONTENT_TYPE_LATEST
