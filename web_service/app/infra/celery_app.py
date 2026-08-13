from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "web_service",
    broker=settings.RABBITMQ_URL,
    backend=settings.REDIS_URL,
    include=["app.tasks.llm_tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    result_expires=60 * 60,
    task_track_started=True,
    broker_connection_retry_on_startup=True,
)
