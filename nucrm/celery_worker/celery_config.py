"""
Celery Worker Configuration
Background task processing
"""
import os
from celery import Celery
from celery.schedules import crontab

# Celery configuration
celery_app = Celery(
    'nucrm',
    broker=os.getenv('CELERY_BROKER_URL', 'redis://redis:6379/1'),
    backend=os.getenv('CELERY_RESULT_BACKEND', 'redis://redis:6379/2'),
    include=['celery_worker.tasks']
)

# Configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes max
    task_soft_time_limit=240,  # 4 minutes soft limit
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    
    # Retry settings
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_default_retry_delay=60,
    task_max_retries=3,
)

# Scheduled tasks (Celery Beat)
celery_app.conf.beat_schedule = {
    # Send daily digest emails
    'send-daily-digest': {
        'task': 'celery_worker.tasks.send_daily_digest',
        'schedule': crontab(hour=8, minute=0),  # 8 AM UTC
    },
    
    # Check for stale deals
    'check-stale-deals': {
        'task': 'celery_worker.tasks.check_stale_deals',
        'schedule': crontab(hour=0, minute=0),  # Midnight UTC
    },
    
    # Process automation rules
    'process-automation': {
        'task': 'celery_worker.tasks.process_automation_rules',
        'schedule': crontab(minute='*/5'),  # Every 5 minutes
    },
    
    # Sync email accounts
    'sync-emails': {
        'task': 'celery_worker.tasks.sync_email_accounts',
        'schedule': crontab(minute='*/15'),  # Every 15 minutes
    },
    
    # Clean up old audit logs
    'cleanup-audit-logs': {
        'task': 'celery_worker.tasks.cleanup_old_data',
        'schedule': crontab(hour=2, minute=0, day_of_week=0),  # 2 AM Sunday
    },
}


if __name__ == '__main__':
    celery_app.start()
