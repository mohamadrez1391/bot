#!/usr/bin/env python
"""
QUICK START SCRIPT
Run this to get the bot running immediately
"""
import os
import sys
import subprocess
from pathlib import Path

print("=" * 70)
print("TELEGRAM BOT - QUICK START")
print("=" * 70)

# Change to script directory
os.chdir(Path(__file__).parent)

# Step 1: Install packages
print("\n[1/6] Installing Python packages...")
try:
    result = subprocess.run(
        [sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'],
        capture_output=True,
        text=True,
        check=True
    )
    print("    [OK] Packages installed successfully")
except subprocess.CalledProcessError as e:
    print(f"    [ERROR] Package installation failed:")
    print(f"    {e.stderr}")
    print("\n    Manual fix: pip install -r requirements.txt")
    sys.exit(1)

# Step 2: Setup Django
print("\n[2/6] Setting up Django...")
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

try:
    import django
    django.setup()
    print("    [OK] Django initialized")
except Exception as e:
    print(f"    [ERROR] Django setup failed: {e}")
    sys.exit(1)

# Step 3: Run migrations
print("\n[3/6] Running database migrations...")
from django.core.management import call_command
try:
    call_command('migrate', '--run-syncdb', verbosity=1)
    print("    [OK] Migrations completed")
except Exception as e:
    print(f"    [ERROR] Migrations failed: {e}")
    print("    Try: python manage.py migrate")

# Step 4: Create admin user
print("\n[4/6] Creating admin user...")
from django.contrib.auth.models import User
if not User.objects.filter(username='admin').exists():
    try:
        User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print("    [OK] Admin user created (admin/admin123)")
    except Exception as e:
        print(f"    [ERROR] Could not create admin user: {e}")
else:
    print("    [OK] Admin user already exists")

# Step 5: Test Telegram
print("\n[5/6] Testing Telegram connection...")
import httpx
from decouple import config

bot_token = config('BOT_TOKEN', default='')
channel_id = config('CHANNEL_ID', default='@M_KH_Digit')

if bot_token:
    try:
        resp = httpx.get(f'https://api.telegram.org/bot{bot_token}/getMe', timeout=10)
        data = resp.json()

        if data.get('ok'):
            bot_info = data['result']
            print(f"    [OK] Bot connected: @{bot_info['username']}")
        else:
            print(f"    [WARNING] Bot connection issue: {data}")
    except Exception as e:
        print(f"    [WARNING] Could not test bot: {e}")
        print("    (Bot will still work if token is correct)")
else:
    print("    [WARNING] BOT_TOKEN not set in .env")

# Step 6: Start server
print("\n[6/6] Starting Django server...")
print("\n" + "=" * 70)
print("SETUP COMPLETE!")
print("=" * 70)
print("\nThe bot is now ready to run!")
print("\nTo start the server, run:")
print("  python manage.py runserver 0.0.0.0:8000")
print("\nTo start the scheduler (in separate terminal), run:")
print("  python run_bot.py")
print("\nAccess the admin panel at:")
print("  http://localhost:8000/admin/")
print("  Username: admin")
print("  Password: admin123")
print("\n" + "=" * 70)

# Ask if user wants to start server now
response = input("\nStart the server now? (y/n): ").lower().strip()
if response == 'y' or response == 'yes':
    print("\nStarting server on http://localhost:8000")
    print("Press Ctrl+C to stop the server")
    try:
        call_command('runserver', '0.0.0.0:8000')
    except KeyboardInterrupt:
        print("\nServer stopped")
else:
    print("\nYou can start the server later with:")
    print("  python manage.py runserver 0.0.0.0:8000")
