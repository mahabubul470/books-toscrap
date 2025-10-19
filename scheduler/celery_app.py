"""Celery application configuration."""

from celery import Celery
from celery.schedules import crontab

from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)

# Create Celery app
app = Celery(
    "books_crawler",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

# Configure Celery
app.conf.update(
    task_serializer=settings.celery_task_serializer,
    result_serializer=settings.celery_result_serializer,
    accept_content=[settings.celery_accept_content] if isinstance(settings.celery_accept_content, str) else settings.celery_accept_content,
    timezone=settings.celery_timezone,
    enable_utc=settings.celery_enable_utc,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max per task
    task_soft_time_limit=3000,  # 50 minutes soft limit
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,
)

# Auto-discover tasks
app.autodiscover_tasks(["scheduler"])

# Periodic task schedule
if settings.enable_scheduler:
    app.conf.beat_schedule = {
        "crawl-books-daily": {
            "task": "scheduler.tasks.crawl_books_task",
            "schedule": crontab(
                hour=settings.schedule_hour,
                minute=settings.schedule_minute,
            ),
            "options": {"expires": 3600},
        },
    }

    logger.info(
        "celery_beat_configured",
        schedule=f"{settings.schedule_hour}:{settings.schedule_minute:02d}",
    )

logger.info("celery_app_initialized")
