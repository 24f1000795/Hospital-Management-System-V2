#!/usr/bin/env python
"""
Celery Worker Entry Point

Run with:
celery -A celery_worker.celery worker --loglevel=info --pool=solo

For periodic tasks (beat scheduler):
celery -A celery_worker.celery beat --loglevel=info
"""

from app import create_app
from celery_config import make_celery

app = create_app()
celery = make_celery(app)

# Import tasks to register them
import tasks

if __name__ == '__main__':
    celery.start()