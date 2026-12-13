#!/usr/bin/env python
"""
Test script for the Telegram bot
Run this to diagnose issues
"""
import os
import sys
from pathlib import Path

# Add the backend directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 60)
print("TELEGRAM BOT DIAGNOSTIC TEST")
print("=" * 60)

# Step 1: Check Python version
print("\n1. Python Version:")
print(f"   {sys.version}")
print(f"   Executable: {sys.executable}")

# Step 2: Check required packages
print("\n2. Checking required packages:")
required_packages = [
    'django',
    'httpx',
    'celery',
    'rest_framework',
    'decouple',
    'openai',
    'feedparser',
]

missing_packages = []
for package in required_packages:
    try:
        __import__(package)
        print(f"   [OK] {package}")
    except ImportError as e:
        print(f"   [MISSING] {package}")
        missing_packages.append(package)

if missing_packages:
    print(f"\n   Missing packages: {', '.join(missing_packages)}")
    print("   Run: pip install -r requirements.txt")
else:
    print("\n   All packages installed!")

# Step 3: Check .env file
print("\n3. Checking .env file:")
env_path = Path(__file__).parent / '.env'
if env_path.exists():
    print("   [OK] .env file exists")
    from decouple import config
    try:
        bot_token = config('BOT_TOKEN', default='')
        channel_id = config('CHANNEL_ID', default='')
        print(f"   BOT_TOKEN: {bot_token[:20]}...{bot_token[-10:]}" if bot_token else "   BOT_TOKEN: [EMPTY]")
        print(f"   CHANNEL_ID: {channel_id}")
    except Exception as e:
        print(f"   [ERROR] Reading .env: {e}")
else:
    print("   [ERROR] .env file not found!")

# Step 4: Django setup
print("\n4. Django Setup:")
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
try:
    import django
    django.setup()
    print("   [OK] Django initialized successfully")

    # Step 5: Database check
    print("\n5. Database Check:")
    from django.contrib.auth.models import User
    admin_exists = User.objects.filter(username='admin').exists()
    print(f"   Admin user exists: {admin_exists}")

    # Step 6: Test Telegram API connection
    print("\n6. Testing Telegram API Connection:")
    import httpx
    from decouple import config

    bot_token = config('BOT_TOKEN', default='')
    if bot_token:
        try:
            resp = httpx.get(f'https://api.telegram.org/bot{bot_token}/getMe', timeout=10)
            data = resp.json()
            if data.get('ok'):
                bot_info = data['result']
                print(f"   [OK] Bot connected successfully!")
                print(f"   Bot Username: @{bot_info.get('username')}")
                print(f"   Bot Name: {bot_info.get('first_name')}")
            else:
                print(f"   [ERROR] API returned: {data}")
        except Exception as e:
            print(f"   [ERROR] Connection failed: {e}")
    else:
        print("   [ERROR] BOT_TOKEN not set in .env")

    # Step 7: Test sending message (dry run)
    print("\n7. Testing Message Sending (dry run):")
    channel_id = config('CHANNEL_ID', default='')
    if bot_token and channel_id:
        print(f"   Channel: {channel_id}")
        print("   [NOTE] Actual send test skipped - run test_send_message.py to test")
    else:
        print("   [ERROR] Missing BOT_TOKEN or CHANNEL_ID")

except Exception as e:
    print(f"\n   [CRITICAL ERROR] Django setup failed: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("DIAGNOSTIC COMPLETE")
print("=" * 60)
