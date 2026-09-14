import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.ai_insight import AIInsight
from app.models.batch import Batch
from app.models.dataset import Dataset
from app.models.user import User
from app.services.drift_report_service import get_drift_report_by_batch


def _get_authorized_batch(
    db: Session,
    batch_id: int,
    current_user: User
) -> Batch:

    batch = (
        db.query(Batch)
        .filter(Batch.id == batch_id)
        .first()
    )

    if not batch:
        raise HTTPException(
            status_code=404,
            detail="Batch not found."
        )

    dataset = (
        db.query(Dataset)
        .filter(Dataset.id == batch.dataset_id)
        .first()
    )

    if not dataset:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    if dataset.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to access this batch."
        )

    return batch


def _get_authorized_ai_insight(
    db: Session,
    insight_id: int,
    current_user: User
) -> AIInsight:

    ai_insight = (
        db.query(AIInsight)
        .filter(AIInsight.id == insight_id)
        .first()
    )

    if not ai_insight:
        raise HTTPException(
            status_code=404,
            detail="AI Insight not found."
        )

    _get_authorized_batch(
        db=db,
        batch_id=ai_insight.batch_id,
        current_user=current_user
    )

    return ai_insight


def create_ai_insight(
    db: Session,
    batch_id: int,
    insight: str,
    recommendation: str
):
    ai_insight = AIInsight(
        batch_id=batch_id,
        insight=insight,
        recommendation=recommendation
    )

    db.add(ai_insight)
    db.commit()
    db.refresh(ai_insight)

    return ai_insight


def get_all_ai_insights(
    db: Session,
    current_user: User
):
    return (
        db.query(AIInsight)
        .join(Batch)
        .join(Dataset)
        .filter(
            Dataset.owner_id == current_user.id
        )
        .all()
    )


def get_ai_insight_by_id(
    db: Session,
    insight_id: int,
    current_user: User
):
    return _get_authorized_ai_insight(
        db=db,
        insight_id=insight_id,
        current_user=current_user
    )


def get_ai_insights_by_batch(
    db: Session,
    batch_id: int,
    current_user: User
):
    _get_authorized_batch(
        db=db,
        batch_id=batch_id,
        current_user=current_user
    )

    return (
        db.query(AIInsight)
        .filter(
            AIInsight.batch_id == batch_id
        )
        .all()
    )


def _severity_for_health_score(health_score: float) -> str:
    if health_score >= 90:
        return "none"
    if health_score >= 70:
        return "minor"
    if health_score >= 40:
        return "moderate"
    return "critical"


def _feature_statistics(report) -> list[dict]:
    features = set(report.psi_results or {})
    features.update(report.ks_results or {})
    features.update(report.chi_square_results or {})
    features.update(report.js_results or {})
    features.update(report.missing_value_drift or {})

    statistics = []
    for feature in sorted(features):
        psi = (report.psi_results or {}).get(feature, {})
        ks = (report.ks_results or {}).get(feature, {})
        chi_square = (report.chi_square_results or {}).get(feature, {})
        js = (report.js_results or {}).get(feature, {})
        missing = (report.missing_value_drift or {}).get(feature, {})
        statistics.append({
            "feature": feature,
            "psi": psi.get("psi") if isinstance(psi, dict) else psi,
            "psi_status": psi.get("status") if isinstance(psi, dict) else None,
            "ks_statistic": ks.get("ks_statistic") if isinstance(ks, dict) else None,
            "ks_p_value": ks.get("p_value") if isinstance(ks, dict) else None,
            "ks_drift_detected": ks.get("drift_detected") if isinstance(ks, dict) else None,
            "chi_square": chi_square,
            "js_divergence": js.get("js_divergence") if isinstance(js, dict) else js,
            "missing_value_drift": missing,
        })
    return statistics


def _build_ai_report_prompt(report) -> str:
    summary = {
        "health_score": report.health_score,
        "severity": _severity_for_health_score(report.health_score),
        "feature_statistics": _feature_statistics(report),
    }
    return (
        "You are a data-drift analyst writing for business stakeholders. "
        "Use only the structured drift statistics below. Explain the overall severity, "
        "the most important feature drift with relevant values, likely business/model impact, "
        "and practical next steps. Do not invent data or claim causation. "
        "Return a concise plain-English report with short paragraphs.\n\n"
        f"DRIFT_STATISTICS_JSON:\n{json.dumps(summary, default=str)}"
    )


def _get_ai_report_configuration() -> tuple[str, str, str]:
    provider = (settings.AI_REPORT_PROVIDER or "").strip().casefold()
    api_key = (settings.OPENAI_API_KEY or "").strip()
    openai_model = (settings.OPENAI_MODEL or "").strip()
    ollama_base_url = (settings.OLLAMA_BASE_URL or "").strip().rstrip("/")
    ollama_model = (settings.OLLAMA_MODEL or "").strip()

    if provider == "ollama":
        if not ollama_base_url or not ollama_model:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Local AI report generation needs OLLAMA_BASE_URL and OLLAMA_MODEL.",
            )
        return provider, ollama_base_url, ollama_model

    if provider != "openai":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI report generation requires AI_REPORT_PROVIDER=openai or ollama.",
        )

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "AI report generation needs an OpenAI API key. Set OPENAI_API_KEY in "
                ".env.docker (Docker) or .env (local), then restart the API."
            ),
        )

    if not openai_model:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI report generation needs OPENAI_MODEL (for example, gpt-4.1-mini).",
        )

    return provider, api_key, openai_model


def _generate_openai_report(prompt: str, api_key: str, model: str) -> str:
    """Generate a report through OpenAI's chat-completions API without persisting it."""
    payload = json.dumps({
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "Produce accurate, business-readable data-drift reports.",
            },
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
    }).encode("utf-8")
    request = Request(
        "https://api.openai.com/v1/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
        text = result["choices"][0]["message"]["content"]
        if not isinstance(text, str) or not text.strip():
            raise ValueError("The LLM returned an empty report.")
        return text.strip()
    except HTTPError as exc:
        if exc.code == status.HTTP_401_UNAUTHORIZED:
            detail = "OpenAI rejected the configured API key. Update OPENAI_API_KEY and restart the API."
        elif exc.code == status.HTTP_429_TOO_MANY_REQUESTS:
            detail = "OpenAI rate limit or quota was reached. Please try again shortly."
        else:
            detail = f"OpenAI could not generate the report (HTTP {exc.code}). Please try again."
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=detail,
        ) from exc
    except (URLError, OSError, KeyError, IndexError, TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI report generation is temporarily unavailable.",
        ) from exc


def _generate_ollama_report(prompt: str, base_url: str, model: str) -> str:
    """Generate a local report through Ollama without sending data to a cloud provider."""
    payload = json.dumps({
        "model": model,
        "prompt": prompt,
        "system": "Produce accurate, business-readable data-drift reports.",
        "stream": False,
        "options": {"temperature": 0.2},
    }).encode("utf-8")
    request = Request(
        f"{base_url}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))
        text = result["response"]
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Ollama returned an empty report.")
        return text.strip()
    except HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Ollama could not generate the report (HTTP {exc.code}).",
        ) from exc
    except (URLError, OSError, KeyError, TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Local Ollama is unavailable. Start Ollama and make sure the configured "
                "model has been downloaded."
            ),
        ) from exc


def generate_ai_drift_report(
    db: Session,
    batch_id: int,
    current_user: User,
) -> dict:
    report = get_drift_report_by_batch(db, batch_id, current_user)
    provider, connection, model = _get_ai_report_configuration()
    prompt = _build_ai_report_prompt(report)
    text = (
        _generate_ollama_report(prompt, connection, model)
        if provider == "ollama"
        else _generate_openai_report(prompt, connection, model)
    )

    return {"batch_id": batch_id, "report": text, "model": model}
