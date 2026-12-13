#!/usr/bin/env python
"""
COMPREHENSIVE DIAGNOSIS AND FIX SCRIPT
This script will diagnose issues and attempt to fix common problems
"""
import os
import sys
import subprocess
from pathlib import Path

print("=" * 70)
print("TELEGRAM BOT - COMPREHENSIVE DIAGNOSIS")
print("=" * 70)

# ============================================
# PHASE 1: Environment Check
# ============================================
print("\n" + "=" * 70)
print("PHASE 1: ENVIRONMENT CHECK")
print("=" * 70)

print(f"\nPython Version: {sys.version}")
print(f"Python Path: {sys.executable}")
print(f"Working Directory: {os.getcwd()}")

# Check for virtual environment
venv_path = Path(__file__).parent / 'venv'
if venv_path.exists():
    print(f"\n[OK] Virtual environment found at: {venv_path}")
else:
    print(f"\n[WARNING] No virtual environment found")
    print("  Consider creating one: python -m venv venv")

# ============================================
# PHASE 2: Package Installation
# ============================================
print("\n" + "=" * 70)
print("PHASE 2: PACKAGE CHECK")
print("=" * 70)

required_packages = {
    'django': 'Django',
    'httpx': 'httpx',
    'celery': 'celery',
    'decouple': 'python-decouple',
    'rest_framework': 'djangorestframework',
    'openai': 'openai',
    'feedparser': 'feedparser',
    'PIL': 'Pillow',
    'corsheaders': 'django-cors-headers',
    'django_celery_beat': 'django-celery-beat',
    'django_celery_results': 'django-celery-results',
    'drf_spectacular': 'drf-spectacular',
}

missing = []
installed = []
for module_name, package_name in required_packages.items():
    try:
        __import__(module_name)
        installed.append(package_name)
        print(f"  [OK] {package_name}")
    except ImportError:
        missing.append(package_name)
        print(f"  [MISSING] {package_name}")

if missing:
    print(f"\n  [ACTION REQUIRED] Missing {len(missing)} packages:")
    print(f"  pip install {' '.join(missing)}")
else:
    print(f"\n  [OK] All {len(installed)} packages installed")

# ============================================
# PHASE 3: Django Configuration
# ============================================
print("\n" + "=" * 70)
print("PHASE 3: DJANGO CONFIGURATION")
print("=" * 70)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, str(Path(__file__).parent))

try:
    import django
    django.setup()
    print("[OK] Django initialized successfully")
except Exception as e:
    print(f"[CRITICAL ERROR] Django initialization failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================
# PHASE 4: .env File Check
# ============================================
print("\n" + "=" * 70)
print("PHASE 4: ENVIRONMENT VARIABLES")
print("=" * 70)

env_file = Path(__file__).parent / '.env'
if env_file.exists():
    print(f"[OK] .env file exists at: {env_file}")

    from decouple import config

    # Check critical variables
    variables = {
        'BOT_TOKEN': 'Telegram Bot Token',
        'CHANNEL_ID': 'Telegram Channel ID',
        'OPENAI_API_KEY': 'OpenAI API Key',
        'OPENROUTER_API_KEY': 'OpenRouter API Key',
    }

    for var_name, description in variables.items():
        value = config(var_name, default='')
        if value:
            # Mask sensitive values
            if 'KEY' in var_name or 'TOKEN' in var_name:
                masked = value[:10] + '...' + value[-5:] if len(value) > 15 else '***'
                print(f"  [OK] {description}: {masked}")
            else:
                print(f"  [OK] {description}: {value}")
        else:
            print(f"  [WARNING] {description} not set")
else:
    print("[ERROR] .env file not found!")
    print("  Create .env file with required variables")

# ============================================
# PHASE 5: Database Setup
# ============================================
print("\n" + "=" * 70)
print("PHASE 5: DATABASE SETUP")
print("=" * 70)

from django.db import connection
from django.core.management import call_command

# Check if database exists
db_path = Path(__file__).parent / 'db.sqlite3'
if db_path.exists():
    print(f"[OK] Database exists: {db_path}")
else:
    print("[INFO] Database not found, will create")

# Run migrations
print("\nRunning migrations...")
try:
    call_command('migrate', '--run-syncdb', verbosity=1)
    print("[OK] Migrations completed successfully")
except Exception as e:
    print(f"[ERROR] Migrations failed: {e}")
    print("  Try running manually: python manage.py migrate")

# Check tables
print("\nChecking database tables...")
with connection.cursor() as cursor:
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    print(f"  Found {len(tables)} tables")
    if len(tables) < 10:
        print(f"  Tables: {', '.join(tables[:10])}...")

# ============================================
# PHASE 6: User Management
# ============================================
print("\n" + "=" * 70)
print("PHASE 6: USER MANAGEMENT")
print("=" * 70)

from django.contrib.auth.models import User

admin_exists = User.objects.filter(username='admin').exists()
if admin_exists:
    print("[OK] Admin user exists")
else:
    print("[INFO] Creating admin superuser...")
    try:
        User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print("[OK] Admin user created (username: admin, password: admin123)")
    except Exception as e:
        print(f"[ERROR] Could not create admin user: {e}")

user_count = User.objects.count()
print(f"  Total users: {user_count}")

# ============================================
# PHASE 7: Telegram API Test
# ============================================
print("\n" + "=" * 70)
print("PHASE 7: TELEGRAM API TEST")
print("=" * 70)

import httpx
from decouple import config

bot_token = config('BOT_TOKEN', default='')
channel_id = config('CHANNEL_ID', default='@M_KH_Digit')

if not bot_token:
    print("[ERROR] BOT_TOKEN not configured")
    print("  Add BOT_TOKEN to .env file")
else:
    print(f"Bot Token: {bot_token[:15]}...")
    print(f"Channel: {channel_id}")

    # Test 1: getMe
    print("\n  Test 1: Bot Connection (getMe)")
    try:
        resp = httpx.get(f'https://api.telegram.org/bot{bot_token}/getMe', timeout=10)
        data = resp.json()

        if data.get('ok'):
            bot_info = data['result']
            print(f"    [OK] Bot connected successfully!")
            print(f"    Bot Username: @{bot_info.get('username')}")
            print(f"    Bot Name: {bot_info.get('first_name')}")
            print(f"    Bot ID: {bot_info.get('id')}")
        else:
            print(f"    [ERROR] API returned error: {data}")
    except httpx.TimeoutException:
        print("    [ERROR] Request timed out (check internet connection)")
    except Exception as e:
        print(f"    [ERROR] Connection failed: {e}")

    # Test 2: getChat
    print("\n  Test 2: Channel Access (getChat)")
    try:
        resp = httpx.get(
            f'https://api.telegram.org/bot{bot_token}/getChat',
            params={'chat_id': channel_id},
            timeout=10
        )
        data = resp.json()

        if data.get('ok'):
            chat_info = data['result']
            print(f"    [OK] Channel accessible!")
            print(f"    Title: {chat_info.get('title')}")
            print(f"    Type: {chat_info.get('type')}")
        else:
            print(f"    [WARNING] Channel access issue: {data.get('description', 'Unknown error')}")
            print(f"    Make sure the bot is an admin in the channel")
    except Exception as e:
        print(f"    [ERROR] {e}")

    # Test 3: sendMessage
    print("\n  Test 3: Send Message")
    test_message = "Bot diagnostic test - please ignore"
    try:
        resp = httpx.post(
            f'https://api.telegram.org/bot{bot_token}/sendMessage',
            json={
                'chat_id': channel_id,
                'text': test_message,
                'parse_mode': 'HTML',
            },
            timeout=30
        )
        data = resp.json()

        if data.get('ok'):
            msg_id = data['result']['message_id']
            print(f"    [OK] Message sent successfully!")
            print(f"    Message ID: {msg_id}")

            # Cleanup
            print("\n    Cleaning up test message...")
            resp = httpx.post(
                f'https://api.telegram.org/bot{bot_token}/deleteMessage',
                json={'chat_id': channel_id, 'message_id': msg_id},
                timeout=10
            )
            if resp.json().get('ok'):
                print("    [OK] Test message deleted")
            else:
                print("    [WARNING] Could not delete test message")
        else:
            error_desc = data.get('description', 'Unknown error')
            print(f"    [ERROR] Send failed: {error_desc}")

            if 'not enough rights' in error_desc.lower():
                print("    [HINT] Bot needs admin privileges in the channel")
            elif 'chat not found' in error_desc.lower():
                print("    [HINT] Check channel ID - should be @channel_name or numeric ID")

    except httpx.TimeoutException:
        print("    [ERROR] Request timed out")
    except Exception as e:
        print(f"    [ERROR] {e}")

# ============================================
# PHASE 8: Code Issues Detection
# ============================================
print("\n" + "=" * 70)
print("PHASE 8: CODE ISSUES DETECTION")
print("=" * 70)

issues_found = []

# Check for import issues in core/views.py
views_file = Path(__file__).parent / 'core' / 'views.py'
if views_file.exists():
    content = views_file.read_text(encoding='utf-8')

    # Check for the missing import bug
    if 'models.Sum' in content and 'from django.db import models' not in content.split('class DashboardView')[0]:
        issues_found.append({
            'file': 'core/views.py',
            'issue': 'Missing import: from django.db import models',
            'line': '~line 37 (in DashboardView.get)',
            'fix': 'Add "from django.db import models" after other imports'
        })

# Check for other common issues
for app_name in ['news', 'telegram', 'content', 'ai', 'scheduler', 'analytics', 'comments', 'users', 'images']:
    app_file = Path(__file__).parent / 'apps' / app_name / 'models.py'
    if app_file.exists():
        content = app_file.read_text(encoding='utf-8')
        # Check for missing imports
        if 'models.ForeignKey' in content and 'from django.db import models' not in content:
            issues_found.append({
                'file': f'apps/{app_name}/models.py',
                'issue': 'Missing models import',
                'fix': 'Add "from django.db import models"'
            })

if issues_found:
    print(f"\n[WARNING] Found {len(issues_found)} potential issues:\n")
    for i, issue in enumerate(issues_found, 1):
        print(f"  {i}. File: {issue['file']}")
        print(f"     Issue: {issue['issue']}")
        if 'line' in issue:
            print(f"     Location: {issue['line']}")
        print(f"     Fix: {issue['fix']}")
        print()
else:
    print("[OK] No obvious code issues detected")

# ============================================
# PHASE 9: Recommendations
# ============================================
print("\n" + "=" * 70)
print("PHASE 9: RECOMMENDATIONS")
print("=" * 70)

recommendations = []

if missing:
    recommendations.append("Install missing packages: pip install -r requirements.txt")

if not admin_exists:
    recommendations.append("Admin user created - you can now login to /admin/")

if not db_path.exists():
    recommendations.append("Database created - run migrations if needed")

if bot_token:
    recommendations.append("Test the bot manually with: python test_send_message.py")
    recommendations.append("Start the server: python manage.py runserver 0.0.0.0:8000")
    recommendations.append("Start the scheduler: python run_bot.py")

if issues_found:
    recommendations.append("Fix the code issues listed above before running the server")

print("\n[RECOMMENDATIONS]")
for i, rec in enumerate(recommendations, 1):
    print(f"  {i}. {rec}")

# ============================================
# PHASE 10: Quick Commands
# ============================================
print("\n" + "=" * 70)
print("PHASE 10: QUICK COMMANDS")
print("=" * 70)

print("\nTo run the bot, execute these commands in order:")
print("\n1. Install dependencies:")
print("   pip install -r requirements.txt")
print("\n2. Run database migrations:")
print("   python manage.py migrate")
print("\n3. Create admin user (if not exists):")
print("   python manage.py createsuperuser")
print("\n4. Test Telegram connection:")
print("   python test_send_message.py")
print("\n5. Start Django server:")
print("   python manage.py runserver 0.0.0.0:8000")
print("\n6. Start bot scheduler (in separate terminal):")
print("   python run_bot.py")
print("\n7. Access admin panel:")
print("   http://localhost:8000/admin/")
print("   Username: admin")
print("   Password: admin123")

print("\n" + "=" * 70)
print("DIAGNOSIS COMPLETE")
print("=" * 70)
