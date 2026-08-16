"""
Run with: celery -A app.celery_app.celery_app worker --loglevel=info
(this file exists just as a documented, discoverable entrypoint)
"""
from app.celery_app import celery_app  # noqa: F401
