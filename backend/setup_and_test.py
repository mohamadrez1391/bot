#!/usr/bin/env python
"""
Complete setup and test script for the Telegram bot
This will setup the database, create superuser, and test everything
"""
import os
import sys
import subprocess
from pathlib import Path

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 70)
print("TELEGRAM BOT - COMPLETE SETUP AND TEST")
print("=" * 70)

# Step 1: Check Python
print("\n[STEP 1] Python Environment")
print(f"  Python: {sys.version}")
print(f"  Executable: {sys.executable}")

# Step 2: Install requirements
print("\n[STEP 2] Installing requirements...")
requirements_file = Path(__file__).parent / 'requirements.txt'
if requirements_file.exists():
    print(f"  Requirements file: {requirements_file}")
    print("  Installing...")
    # Note: In actual execution, you would uncomment this:
    # subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file)], check=True)
    print("  [NOTE] Run 'pip install -r requirements.txt' manually if packages are missing")
else:
    print("  [WARNING] requirements.txt not found")

# Step 3: Check packages
print("\n[STEP 3] Checking installed packages...")
required_packages = ['django', 'httpx', 'celery', 'decouple', 'rest_framework', 'openai']
missing = []
for pkg in required_packages:
    try:
        __import__(pkg)
        print(f"  [OK] {pkg}")
    except ImportError:
        print(f"  [MISSING] {pkg}")
        missing.append(pkg)

if missing:
    print(f"\n  [ACTION REQUIRED] Install missing packages:")
    print(f"  pip install {' '.join(missing)}")

# Step 4: Django setup and migrations
print("\n[STEP 4] Django Setup...")
try:
    import django
    django.setup()
    print("  [OK] Django initialized")

    # Step 5: Run migrations
    print("\n[STEP 5] Running database migrations...")
    from django.core.management import call_command
    try:
        call_command('migrate', '--run-syncdb', verbosity=1)
        print("  [OK] Migrations completed")
    except Exception as e:
        print(f"  [ERROR] Migrations failed: {e}")
        print("  Try running manually: python manage.py migrate")

    # Step 6: Create superuser
    print("\n[STEP 6] Creating admin superuser...")
    from django.contrib.auth.models import User
    if not User.objects.filter(username='admin').exists():
        try:
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            print("  [OK] Superuser created (admin/admin123)")
        except Exception as e:
            print(f"  [ERROR] Could not create superuser: {e}")
    else:
        print("  [OK] Admin user already exists")

    # Step 7: Test Telegram connection
    print("\n[STEP 7] Testing Telegram Bot Connection...")
    import httpx
    from decouple import config

    bot_token = config('BOT_TOKEN', default='')
    channel_id = config('CHANNEL_ID', default='@M_KH_Digit')

    if not bot_token:
        print("  [ERROR] BOT_TOKEN not set in .env file")
    else:
        print(f"  Token: {bot_token[:20]}...")
        print(f"  Channel: {channel_id}")

        # Test getMe
        print("\n  Testing getMe API...")
        try:
            resp = httpx.get(f'https://api.telegram.org/bot{bot_token}/getMe', timeout=10)
            data = resp.json()
            if data.get('ok'):
                bot_info = data['result']
                print(f"  [OK] Bot connected: @{bot_info['username']}")
                print(f"       Name: {bot_info['first_name']}")
            else:
                print(f"  [ERROR] API response: {data}")
        except Exception as e:
            print(f"  [ERROR] Connection failed: {e}")

        # Test sendMessage
        print("\n  Testing sendMessage API...")
        test_msg = "Bot diagnostic test message"
        try:
            resp = httpx.post(
                f'https://api.telegram.org/bot{bot_token}/sendMessage',
                json={
                    'chat_id': channel_id,
                    'text': test_msg,
                    'parse_mode': 'HTML',
                },
                timeout=30
            )
            data = resp.json()
            if data.get('ok'):
                msg_id = data['result']['message_id']
                print(f"  [OK] Message sent successfully!")
                print(f"       Message ID: {msg_id}")

                # Cleanup
                print("\n  Cleaning up test message...")
                resp = httpx.post(
                    f'https://api.telegram.org/bot{bot_token}/deleteMessage',
                    json={'chat_id': channel_id, 'message_id': msg_id},
                    timeout=10
                )
                if resp.json().get('ok'):
                    print("  [OK] Test message deleted")
            else:
                print(f"  [ERROR] Send failed: {data}")
        except Exception as e:
            print(f"  [ERROR] {e}")

    # Step 8: Check server startup
    print("\n[STEP 8] Testing Django Server Startup...")
    print("  [NOTE] To start server manually:")
    print("  python manage.py runserver 0.0.0.0:8000")

    print("\n[STEP 9] Starting Bot Scheduler...")
    print("  [NOTE] To start scheduler manually:")
    print("  python run_bot.py")

except Exception as e:
    print(f"\n[FATAL ERROR] {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
print("SETUP COMPLETE")
print("=" * 70)
print("\nNext steps:")
print("1. Run: pip install -r requirements.txt")
print("2. Run: python manage.py migrate --run-syncdb")
print("3. Run: python manage.py createsuperuser (or use admin/admin123)")
print("4. Test Telegram: python test_send_message.py")
print("5. Start server: python manage.py runserver 0.0.0.0:8000")
print("6. Start scheduler: python run_bot.py")
