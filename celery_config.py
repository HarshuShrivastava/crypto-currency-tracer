"""
Celery Configuration for Cryptocurrency Tracker
Place this in crypto_tracker/celery.py
"""

import os
from celery import Celery
from celery.schedules import crontab
from django.conf import settings

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'crypto_tracker.settings')

app = Celery('crypto_tracker')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Configure Celery Beat schedule
app.conf.beat_schedule = {
    # Update cryptocurrency prices every minute
    'update-cryptocurrency-prices': {
        'task': 'apps.core.tasks.update_cryptocurrency_prices',
        'schedule': 60.0,  # Run every 60 seconds
    },
    
    # Check price alerts every 5 minutes
    'check-price-alerts': {
        'task': 'apps.core.tasks.check_price_alerts',
        'schedule': 300.0,  # Run every 5 minutes
    },
    
    # Collect historical data every hour
    'collect-historical-data': {
        'task': 'apps.core.tasks.collect_historical_data',
        'schedule': crontab(minute=0),  # Run at the top of every hour
    },
    
    # Update portfolio values every 2 minutes
    'update-portfolio-values': {
        'task': 'apps.core.tasks.update_portfolio_values',
        'schedule': 120.0,  # Run every 2 minutes
    },
    
    # Clean up old historical data daily at 2 AM
    'cleanup-old-data': {
        'task': 'apps.core.tasks.cleanup_old_data',
        'schedule': crontab(hour=2, minute=0),  # Run daily at 2 AM
    },
    
    # Send daily portfolio summary at 8 AM
    'send-daily-summary': {
        'task': 'apps.core.tasks.send_daily_portfolio_summary',
        'schedule': crontab(hour=8, minute=0),  # Run daily at 8 AM
    },
    
    # Sync blockchain wallets every 5 minutes
    'sync-blockchain-wallets': {
        'task': 'apps.blockchain.tasks.sync_wallet_balances',
        'schedule': 300.0,  # Run every 5 minutes
    },
}

# Task configuration
app.conf.task_routes = {
    'apps.core.tasks.*': {'queue': 'default'},
    'apps.blockchain.tasks.*': {'queue': 'blockchain'},
    'apps.api.tasks.*': {'queue': 'api'},
}

# Worker configuration
app.conf.worker_prefetch_multiplier = 1
app.conf.task_acks_late = True
app.conf.task_default_expires = 3600  # 1 hour
app.conf.result_expires = 3600  # 1 hour

# Error handling
app.conf.task_reject_on_worker_lost = True
app.conf.task_ignore_result = False

# Configure result backend
app.conf.result_backend = settings.CELERY_RESULT_BACKEND

# Configure broker
app.conf.broker_url = settings.CELERY_BROKER_URL

# Task serialization
app.conf.task_serializer = 'json'
app.conf.result_serializer = 'json'
app.conf.accept_content = ['json']

# Timezone
app.conf.timezone = settings.TIME_ZONE

# Enable_utc
app.conf.enable_utc = settings.USE_TZ


@app.task(bind=True)
def debug_task(self):
    """Debug task to test Celery connection"""
    print(f'Request: {self.request!r}')


# Custom task decorators
from celery import Task
from celery.utils.log import get_task_logger

logger = get_task_logger(__name__)

class BaseTaskWithRetry(Task):
    """Base task with retry configuration"""
    autoretry_for = (Exception,)
    retry_kwargs = {'max_retries': 3, 'countdown': 60}
    retry_backoff = True
    retry_backoff_max = 300
    retry_jitter = True

    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Log task failures"""
        logger.error(f'Task {self.name} failed: {exc}')
        super().on_failure(exc, task_id, args, kwargs, einfo)

    def on_success(self, retval, task_id, args, kwargs):
        """Log task successes"""
        logger.info(f'Task {self.name} completed successfully')
        super().on_success(retval, task_id, args, kwargs)


# Queue priorities
app.conf.task_default_priority = 5
app.conf.worker_direct = True

# Monitor and health checks
app.conf.worker_send_task_events = True
app.conf.task_send_sent_event = True

# Concurrency settings
app.conf.worker_concurrency = 4
app.conf.worker_max_tasks_per_child = 1000

# Memory optimization
app.conf.worker_max_memory_per_child = 200000  # 200MB

# Security
app.conf.security_key = 'celery-security-key'
app.conf.accept_content = ['json']
app.conf.result_expires = 3600
app.conf.result_compression = 'gzip'
app.conf.task_compression = 'gzip'