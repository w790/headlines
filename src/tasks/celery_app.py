from celery import Celery
from celery.schedules import crontab
from decouple import config

CELERY_BROKER_URL = config("CELERY_BROKER_URL", "redis://redis:6379/0")
CELERY_RESULT_BACKEND = config("CELERY_RESULT_BACKEND", "redis://redis:6379/0")

app = Celery("headlines_tasks", broker=CELERY_BROKER_URL, backend=CELERY_RESULT_BACKEND)

app.conf.beat_schedule = {
    "update-news-every-10-minutes": {
        "task": "src.tasks.worker.run_parse_task",
        "schedule": crontab(minute="*/10"),
    },
}

app.conf.timezone = "UTC"
