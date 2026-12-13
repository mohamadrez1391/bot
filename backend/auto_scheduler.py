#!/usr/bin/env python
"""Auto scheduler for Telegram bot"""
import time
import threading
from datetime import datetime
import subprocess
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).parent
PYTHON = sys.executable

print("=" * 60)
print("Telegram Bot Scheduler")
print("=" * 60)

def run_script(script_name):
    """Run a Python script"""
    script_path = BACKEND_DIR / script_name
    if script_path.exists():
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Running {script_name}...")
        try:
            subprocess.run([PYTHON, str(script_path)], cwd=str(BACKEND_DIR), timeout=60)
        except Exception as e:
            print(f"Error: {e}")

def comment_replier():
    """Reply to comments - runs every 5 seconds"""
    sys.path.insert(0, str(BACKEND_DIR))
    from auto_reply_comments import check_and_reply
    while True:
        try:
            check_and_reply()
        except Exception as e:
            print(f"Comment error: {e}")
        time.sleep(5)

def news_checker():
    """Check news - runs every hour but only posts at 9, 14, 20"""
    while True:
        now = datetime.now()
        if now.minute == 0:  # Every hour
            run_script("send_breaking_news.py")
        time.sleep(60)

def fact_scheduler():
    """Send fact at 5 PM"""
    while True:
        now = datetime.now()
        if now.hour == 17 and now.minute == 0:
            run_script("send_fact.py")
            time.sleep(60)
        time.sleep(30)

def main():
    print("\nStarting services...")

    # Comment replier - highest priority
    t1 = threading.Thread(target=comment_replier, daemon=True)
    t1.start()
    print("[OK] Comment replier started (every 5 seconds)")

    # News checker
    t2 = threading.Thread(target=news_checker, daemon=True)
    t2.start()
    print("[OK] News checker started (posts at 9, 14, 20)")

    # Fact scheduler
    t3 = threading.Thread(target=fact_scheduler, daemon=True)
    t3.start()
    print("[OK] Fact scheduler started (daily at 5 PM)")

    print("\n" + "=" * 60)
    print("All services running!")
    print("- Comments: Every 5 seconds")
    print("- News: 3 times/day (9, 14, 20)")
    print("- Fact: Daily at 5 PM")
    print("Press Ctrl+C to stop")
    print("=" * 60)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopped!")

if __name__ == "__main__":
    main()
