from src.tasks.base_app import celery_app
from celery.schedules import crontab

import src.tasks.worker 

celery_app.conf.beat_schedule = {
    "parse-news-every-60-seconds": {
        "task": "src.tasks.worker.run_parse_task",
        "schedule": 60.0,
    },
}

app = celery_app
