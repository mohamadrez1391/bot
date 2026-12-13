#!/usr/bin/env python
"""
Bot Monitor - Keeps the bot running for 5+ days
Checks health every minute and restarts services if needed
"""
import time
import httpx
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Configuration
CHECK_INTERVAL = 60  # Check every minute
MAX_RESTARTS = 100  # Max restarts before giving up
HEALTH_URL = "http://localhost:8000/api/health/"
TELEGRAM_BOT_TOKEN = "8915282363:AAED0reFfqxXzkHT3R9VUDhTQz7Tl4joORQ"

# Track stats
restart_count = 0
last_restart = None
start_time = datetime.now()
errors = []

def log(message):
    """Log with timestamp"""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}")

def check_http_health():
    """Check if web server is responding"""
    try:
        response = httpx.get(HEALTH_URL, timeout=10)
        return response.status_code == 200
    except:
        return False

def check_telegram():
    """Check if Telegram bot is responding"""
    try:
        response = httpx.get(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getMe",
            timeout=10
        )
        data = response.json()
        return data.get("ok", False)
    except:
        return False

def check_scheduler():
    """Check if scheduler process is running"""
    try:
        import subprocess
        result = subprocess.run(
            ["pgrep", "-f", "auto_scheduler"],
            capture_output=True,
            timeout=5
        )
        return result.returncode == 0
    except:
        # On Windows, try tasklist
        try:
            result = subprocess.run(
                ["tasklist", "/FI", "IMAGENAME eq python.exe"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return "python" in result.stdout.lower()
        except:
            return True  # Assume ok if can't check

def restart_services():
    """Restart all Docker services"""
    global restart_count, last_restart

    if restart_count >= MAX_RESTARTS:
        log(f"[CRITICAL] Max restarts ({MAX_RESTARTS}) reached. Manual intervention needed!")
        return False

    log("Restarting services...")
    try:
        subprocess.run(
            ["docker", "compose", "restart"],
            cwd=Path(__file__).parent.parent,
            timeout=60
        )
        restart_count += 1
        last_restart = datetime.now()
        log(f"Services restarted (Total restarts: {restart_count})")
        time.sleep(30)  # Wait for services to start
        return True
    except Exception as e:
        log(f"Error restarting: {e}")
        return False

def cleanup_memory():
    """Cleanup memory by running Python GC"""
    import gc
    gc.collect()
    logger.info("Memory cleanup performed")

def main():
    """Main monitoring loop"""
    global restart_count

    log("=" * 60)
    log("Bot Monitor Started")
    log(f"Max uptime: 5 days")
    log(f"Check interval: {CHECK_INTERVAL} seconds")
    log(f"Max restarts: {MAX_RESTARTS}")
    log("=" * 60)

    consecutive_failures = 0

    while True:
        try:
            # Check HTTP health
            http_ok = check_http_health()

            # Check Telegram
            telegram_ok = check_telegram()

            # Check scheduler
            scheduler_ok = check_scheduler()

            # Log status
            uptime = datetime.now() - start_time
            log(f"Status: HTTP={'✓' if http_ok else '✗'} | "
                f"Telegram={'✓' if telegram_ok else '✗'} | "
                f"Scheduler={'✓' if scheduler_ok else '✗'} | "
                f"Uptime: {uptime.days}d {uptime.seconds//3600}h | "
                f"Restarts: {restart_count}")

            # If any service is down
            if not http_ok or not telegram_ok or not scheduler_ok:
                consecutive_failures += 1
                log(f"Service failure detected ({consecutive_failures} consecutive)")

                if consecutive_failures >= 3:
                    log("Multiple failures detected, restarting...")
                    if restart_services():
                        consecutive_failures = 0
                    else:
                        log("Restart failed, will retry next cycle")
            else:
                consecutive_failures = 0

                # Cleanup memory every hour
                if uptime.seconds % 3600 < CHECK_INTERVAL:
                    cleanup_memory()

            # Check if we've exceeded 5 days
            if uptime.days >= 5:
                log("=" * 60)
                log("5 days uptime reached!")
                log("Consider restarting the computer for optimal performance")
                log("=" * 60)

        except Exception as e:
            log(f"Monitor error: {e}")
            errors.append(str(e))

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    import logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(message)s'
    )
    logger = logging.getLogger(__name__)
    main()
