from celery import Celery
from celery.schedules import crontab

from app.core.config import settings


def build_beat_schedule(
    enabled: bool,
    minute: str,
    hour: str,
    day_of_week: str,
) -> dict:
    if not enabled:
        return {}
    return {
        "dispatch-scheduled-auto-checks": {
            "task": "dispatch_scheduled_auto_checks",
            "schedule": crontab(
                minute=minute,
                hour=hour,
                day_of_week=day_of_week,
            ),
        }
    }

celery_app = Celery(
    "shiftiq",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    imports=("app.tasks.dataset_tasks",),
    beat_schedule=build_beat_schedule(
        settings.AUTO_CHECKS_ENABLED,
        settings.AUTO_CHECKS_CRON_MINUTE,
        settings.AUTO_CHECKS_CRON_HOUR,
        settings.AUTO_CHECKS_CRON_DAY_OF_WEEK,
    ),
)

celery_app.autodiscover_tasks(["app.tasks"])
