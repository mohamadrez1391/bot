#!/usr/bin/env python
"""
Test sending a message to Telegram
"""
import os
import sys
from pathlib import Path

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, str(Path(__file__).parent))

import django
django.setup()

import httpx
from decouple import config

print("=" * 60)
print("TESTING TELEGRAM MESSAGE SEND")
print("=" * 60)

bot_token = config('BOT_TOKEN', default='')
channel_id = config('CHANNEL_ID', default='@M_KH_Digit')

print(f"\nBot Token: {bot_token[:20]}...")
print(f"Channel: {channel_id}")

if not bot_token:
    print("\n[ERROR] BOT_TOKEN not found in .env")
    sys.exit(1)

# Test 1: Get bot info
print("\n1. Getting bot info...")
try:
    resp = httpx.get(f'https://api.telegram.org/bot{bot_token}/getMe', timeout=10)
    data = resp.json()
    if data.get('ok'):
        bot_info = data['result']
        print(f"   [OK] Bot: @{bot_info['username']}")
    else:
        print(f"   [ERROR] {data}")
        sys.exit(1)
except Exception as e:
    print(f"   [ERROR] {e}")
    sys.exit(1)

# Test 2: Send test message
print("\n2. Sending test message...")
test_text = "Test from bot - diagnostic message"

try:
    resp = httpx.post(
        f'https://api.telegram.org/bot{bot_token}/sendMessage',
        json={
            'chat_id': channel_id,
            'text': test_text,
            'parse_mode': 'HTML',
        },
        timeout=30
    )
    data = resp.json()

    if data.get('ok'):
        message_id = data['result']['message_id']
        print(f"   [OK] Message sent successfully!")
        print(f"   Message ID: {message_id}")
        print(f"   Channel: {channel_id}")
        print(f"   Text: {test_text}")

        # Test 3: Delete the test message (cleanup)
        print("\n3. Cleaning up test message...")
        resp = httpx.post(
            f'https://api.telegram.org/bot{bot_token}/deleteMessage',
            json={
                'chat_id': channel_id,
                'message_id': message_id,
            },
            timeout=10
        )
        if resp.json().get('ok'):
            print("   [OK] Test message deleted")
        else:
            print("   [WARNING] Could not delete test message")
    else:
        print(f"   [ERROR] Send failed: {data}")

except httpx.TimeoutException:
    print("   [ERROR] Request timed out")
except Exception as e:
    print(f"   [ERROR] {e}")

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)
