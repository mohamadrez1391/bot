"""
Core Celery tasks.
"""
from celery import shared_task
import logging
from pathlib import Path
from datetime import timedelta
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task
def cleanup_old_logs():
    """Clean up log files older than 30 days."""
    log_dir = Path(__file__).resolve().parent.parent / 'logs'
    if not log_dir.exists():
        return 'No logs directory found'

    cutoff = timezone.now() - timedelta(days=30)
    cleaned = 0

    for log_file in log_dir.glob('*.log'):
        if log_file.stat().st_mtime < cutoff.timestamp():
            log_file.unlink()
            cleaned += 1
            logger.info(f"Cleaned up old log: {log_file.name}")

    return f"Cleaned {cleaned} old log files"
