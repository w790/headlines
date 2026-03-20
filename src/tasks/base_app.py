from decouple import config
from celery import Celery

REDIS_URL = config("REDIS_URL", "redis://redis:6379/0")

celery_app = Celery(
    "headlines_tasks",
    broker=REDIS_URL,
    backend=REDIS_URL
)

celery_app.conf.timezone = "UTC"
