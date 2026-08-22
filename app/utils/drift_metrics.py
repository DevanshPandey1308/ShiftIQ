import numpy as np
import pandas as pd

from scipy.stats import (
    ks_2samp,
    chi2_contingency
)

from scipy.spatial.distance import (
    jensenshannon
)


def _finite_numeric_values(series: pd.Series) -> np.ndarray:
    """Return numeric observations that are safe for statistical comparisons."""
    values = pd.to_numeric(series, errors="coerce").to_numpy(dtype=float, na_value=np.nan)
    return values[np.isfinite(values)]


def _shared_histogram_edges(baseline: np.ndarray, batch: np.ndarray) -> np.ndarray:
    """Build bins that cover both samples, including large distribution shifts."""
    lower = min(float(baseline.min()), float(batch.min()))
    upper = max(float(baseline.max()), float(batch.max()))
    if lower == upper:
        lower -= 0.5
        upper += 0.5
    return np.linspace(lower, upper, 11)


def calculate_psi(
    baseline_df: pd.DataFrame,
    batch_df: pd.DataFrame,
    numeric_columns: list[str]
):
    psi_results = {}

    for column in numeric_columns:

        baseline = _finite_numeric_values(baseline_df[column])
        batch = _finite_numeric_values(batch_df[column])

        if baseline.size == 0 or batch.size == 0:
            psi_results[column] = {
                "psi": 0.0,
                "status": "No Drift"
            }
            continue

        bin_edges = _shared_histogram_edges(baseline, batch)
        baseline_hist, _ = np.histogram(baseline, bins=bin_edges)

        batch_hist, _ = np.histogram(
            batch,
            bins=bin_edges
        )

        baseline_pct = baseline_hist / max(
            baseline_hist.sum(),
            1
        )

        batch_pct = batch_hist / max(
            batch_hist.sum(),
            1
        )

        baseline_pct = np.where(
            baseline_pct == 0,
            0.0001,
            baseline_pct
        )

        batch_pct = np.where(
            batch_pct == 0,
            0.0001,
            batch_pct
        )

        psi = np.sum(
            (baseline_pct - batch_pct)
            * np.log(
                baseline_pct / batch_pct
            )
        )

        psi = float(psi)

        if psi < 0.1:
            status = "No Drift"
        elif psi < 0.25:
            status = "Moderate Drift"
        else:
            status = "Significant Drift"

        psi_results[column] = {
            "psi": round(psi, 4),
            "status": status
        }

    return psi_results


def calculate_ks_test(
    baseline_df: pd.DataFrame,
    batch_df: pd.DataFrame,
    numeric_columns: list[str]
):
    ks_results = {}

    for column in numeric_columns:

        baseline = _finite_numeric_values(baseline_df[column])
        batch = _finite_numeric_values(batch_df[column])

        if baseline.size == 0 or batch.size == 0:
            ks_results[column] = {
                "ks_statistic": 0.0,
                "p_value": 1.0,
                "drift_detected": False
            }
            continue

        statistic, p_value = ks_2samp(
            baseline,
            batch
        )

        ks_results[column] = {
            "ks_statistic": round(float(statistic), 4),
            "p_value": round(float(p_value), 4),
            "drift_detected": bool(p_value < 0.05)
        }

    return ks_results


def calculate_chi_square(
    baseline_df: pd.DataFrame,
    batch_df: pd.DataFrame,
    categorical_columns: list[str]
):
    chi_results = {}

    for column in categorical_columns:

        baseline_counts = baseline_df[column].value_counts()
        batch_counts = batch_df[column].value_counts()

        categories = sorted(
            set(baseline_counts.index).union(
                batch_counts.index
            )
        )

        baseline_freq = [
            baseline_counts.get(category, 0)
            for category in categories
        ]

        batch_freq = [
            batch_counts.get(category, 0)
            for category in categories
        ]

        contingency_table = np.array([
            baseline_freq,
            batch_freq
        ])

        if contingency_table.shape[1] < 2:
            chi_results[column] = {
                "chi_square": 0.0,
                "p_value": 1.0,
                "drift_detected": False
            }
            continue

        try:
            chi2, p_value, _, _ = chi2_contingency(
                contingency_table
            )

            chi_results[column] = {
                "chi_square": round(float(chi2), 4),
                "p_value": round(float(p_value), 4),
                "drift_detected": bool(p_value < 0.05)
            }

        except ValueError:
            chi_results[column] = {
                "chi_square": 0.0,
                "p_value": 1.0,
                "drift_detected": False
            }

    return chi_results


def calculate_js_divergence(
    baseline_df: pd.DataFrame,
    batch_df: pd.DataFrame,
    numeric_columns: list[str],
    categorical_columns: list[str] | None = None,
):
    """Calculate Jensen-Shannon divergence for numeric and categorical fields.

    ``categorical_columns`` is optional to retain compatibility with existing
    numeric-only callers.
    """
    js_results = {}

    for column in numeric_columns:

        baseline = _finite_numeric_values(baseline_df[column])
        batch = _finite_numeric_values(batch_df[column])

        if baseline.size == 0 or batch.size == 0:
            js_results[column] = {
                "js_divergence": 0.0
            }
            continue

        bin_edges = _shared_histogram_edges(baseline, batch)
        baseline_hist, _ = np.histogram(baseline, bins=bin_edges)

        batch_hist, _ = np.histogram(batch, bins=bin_edges)

        # jensenshannon accepts probability vectors.  Normalizing both
        # histogram counts avoids comparing counts to densities when sample
        # sizes differ.
        baseline_probabilities = baseline_hist / baseline_hist.sum()
        batch_probabilities = batch_hist / batch_hist.sum()
        js = jensenshannon(baseline_probabilities, batch_probabilities)

        js_results[column] = {
            "js_divergence": round(float(js), 4) if np.isfinite(js) else 0.0
        }

    for column in categorical_columns or []:
        baseline_counts = baseline_df[column].dropna().value_counts()
        batch_counts = batch_df[column].dropna().value_counts()

        if baseline_counts.empty or batch_counts.empty:
            js_results[column] = {"js_divergence": 0.0}
            continue

        # Preserve a common category order without relying on category values
        # being mutually sortable (for example, mixed string/integer labels).
        categories = baseline_counts.index.union(batch_counts.index)
        baseline_probabilities = np.array(
            [baseline_counts.get(category, 0) for category in categories],
            dtype=float,
        )
        batch_probabilities = np.array(
            [batch_counts.get(category, 0) for category in categories],
            dtype=float,
        )
        baseline_probabilities /= baseline_probabilities.sum()
        batch_probabilities /= batch_probabilities.sum()
        js = jensenshannon(baseline_probabilities, batch_probabilities)

        js_results[column] = {
            "js_divergence": round(float(js), 4) if np.isfinite(js) else 0.0
        }

    return js_results


def calculate_health_score(
    psi_results: dict,
    ks_results: dict,
    chi_square_results: dict,
    js_results: dict,
    missing_value_drift: dict
):
    method_scores = []

    # -----------------------------
    # PSI
    # Weight: 30%
    # -----------------------------
    if psi_results:

        psi_penalties = []

        for result in psi_results.values():

            psi = result.get("psi", 0)

            if psi < 0.1:
                penalty = 0

            elif psi < 0.25:
                penalty = 50

            elif psi < 0.5:
                penalty = 75

            else:
                penalty = 100

            psi_penalties.append(penalty)

        psi_score = 100 - np.mean(
            psi_penalties
        )

        method_scores.append(
            (psi_score, 0.30)
        )

    # -----------------------------
    # KS TEST
    # Weight: 20%
    # -----------------------------
    if ks_results:

        drifted = sum(
            1
            for result in ks_results.values()
            if result.get("drift_detected", False)
        )

        total = len(ks_results)

        ks_score = 100 * (
            1 - (drifted / total)
        )

        method_scores.append(
            (ks_score, 0.20)
        )

    # -----------------------------
    # CHI-SQUARE
    # Weight: 15%
    # -----------------------------
    if chi_square_results:

        drifted = sum(
            1
            for result in chi_square_results.values()
            if result.get("drift_detected", False)
        )

        total = len(chi_square_results)

        chi_score = 100 * (
            1 - (drifted / total)
        )

        method_scores.append(
            (chi_score, 0.15)
        )

    # -----------------------------
    # JS DIVERGENCE
    # Weight: 20%
    # -----------------------------
    if js_results:

        js_penalties = []

        for result in js_results.values():

            js = result.get(
                "js_divergence",
                0
            )

            if js < 0.1:
                penalty = 0

            elif js < 0.2:
                penalty = 40

            elif js < 0.3:
                penalty = 70

            else:
                penalty = 100

            js_penalties.append(penalty)

        js_score = 100 - np.mean(
            js_penalties
        )

        method_scores.append(
            (js_score, 0.20)
        )

    # -----------------------------
    # MISSING VALUE DRIFT
    # Weight: 15%
    # -----------------------------
    if missing_value_drift:

        missing_penalties = []

        for result in missing_value_drift.values():

            status = result.get(
                "status",
                "None"
            )

            if status == "None":
                penalty = 0

            elif status == "Minor":
                penalty = 25

            elif status == "Moderate":
                penalty = 60

            elif status == "Critical":
                penalty = 100

            else:
                penalty = 0

            missing_penalties.append(
                penalty
            )

        missing_score = 100 - np.mean(
            missing_penalties
        )

        method_scores.append(
            (missing_score, 0.15)
        )

    # -----------------------------
    # FINAL WEIGHTED SCORE
    # -----------------------------
    if not method_scores:
        return 100.0

    total_weight = sum(
        weight
        for _, weight in method_scores
    )

    health_score = sum(
        score * weight
        for score, weight in method_scores
    ) / total_weight

    health_score = max(
        0,
        min(100, health_score)
    )

    return round(
        float(health_score),
        2
    )
