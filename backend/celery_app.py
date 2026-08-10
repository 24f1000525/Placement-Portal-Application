from celery import Celery
from celery.schedules import crontab
from app import create_app


flask_app, _ = create_app()
celery = Celery(
    "placement_portal",
    broker=flask_app.config["CELERY_BROKER_URL"],
    backend=flask_app.config["CELERY_RESULT_BACKEND"],
    include=["tasks"],
)
celery.conf.update(
    timezone="Asia/Kolkata",
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    beat_schedule={
        "daily-student-reminders": {"task": "tasks.send_daily_reminders", "schedule": crontab(hour=9, minute=0)},
        "monthly-placement-reports": {"task": "tasks.send_monthly_reports", "schedule": crontab(day_of_month=1, hour=8, minute=0)},
    },
)


class FlaskTask(celery.Task):
    abstract = True
    def __call__(self, *args, **kwargs):
        with flask_app.app_context():
            return self.run(*args, **kwargs)


celery.Task = FlaskTask

# Import task definitions when this module is loaded by the Celery worker.
# Without this, ``celery -A celery_app.celery worker`` has no registration for
# tasks declared in tasks.py.
import tasks  # noqa: E402, F401
