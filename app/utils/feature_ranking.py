from typing import List


def get_feature_severity(
    psi: float,
    ks_drift: bool,
    js: float,
    chi_square_drift: bool = False,
) -> str:
    """
    Determine overall feature severity based on
    PSI, KS Test and JS Divergence.
    """

    score = 0

    # PSI contribution
    if psi >= 0.25:
        score += 2
    elif psi >= 0.10:
        score += 1

    # KS contribution
    if ks_drift:
        score += 1

    # Chi-Square is the categorical counterpart to the KS test.  A detected
    # result supplies the same single severity contribution.
    if chi_square_drift:
        score += 1

    # JS contribution
    if js >= 0.20:
        score += 2
    elif js >= 0.10:
        score += 1

    if score >= 5:
        return "Critical"

    if score >= 3:
        return "Moderate"

    if score >= 1:
        return "Minor"

    return "None"


def rank_features(
    psi_results: dict,
    ks_results: dict,
    js_results: dict,
    chi_square_results: dict | None = None,
    missing_value_drift: dict | None = None,
    baseline_profile: dict | None = None,
    batch_profile: dict | None = None,
) -> List[dict]:

    ranking = []

    chi_square_results = chi_square_results or {}
    missing_value_drift = missing_value_drift or {}
    features = set(psi_results) | set(ks_results) | set(chi_square_results) | set(js_results) | set(missing_value_drift)

    for feature in features:

        psi = psi_results.get(feature, {}).get("psi", 0.0)

        ks = ks_results.get(feature, {}).get("drift_detected", False)

        chi_square = chi_square_results.get(feature, {})
        chi_square_drift = chi_square.get("drift_detected", False)

        js = js_results.get(feature, {}).get("js_divergence", 0.0)
        missing = missing_value_drift.get(feature, {})

        def profile_statistics(profile: dict | None) -> dict | None:
            if not profile:
                return None
            return (
                profile.get("numeric_statistics", {}).get(feature)
                or profile.get("categorical_statistics", {}).get(feature)
            )

        severity = get_feature_severity(
            psi,
            ks,
            js,
            chi_square_drift,
        )

        ranking.append(
            {
                "feature": feature,
                "psi": psi,
                "ks_drift": ks,
                "js_divergence": js,
                "chi_square": chi_square.get("chi_square", 0.0),
                "chi_square_p_value": chi_square.get("p_value", 1.0),
                "chi_square_drift": chi_square_drift,
                "missing_value_drift": missing,
                "baseline_statistics": profile_statistics(baseline_profile),
                "batch_statistics": profile_statistics(batch_profile),
                "severity": severity
            }
        )

    severity_order = {
        "Critical": 4,
        "Moderate": 3,
        "Minor": 2,
        "None": 1
    }

    ranking.sort(
        key=lambda item: (
            severity_order[item["severity"]],
            max(item["psi"], item["js_divergence"])
        ),
        reverse=True
    )

    return ranking
