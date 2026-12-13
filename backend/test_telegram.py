#!/usr/bin/env python
"""Test Telegram bot connection"""
import httpx

token = '8915282363:AAED0reFfqxXzkHT3R9VUDhTQz7Tl4joORQ'
channel = '@M_KH_Digit'

print("Testing Telegram Bot...")
print(f"Token: {token[:20]}...")
print(f"Channel: {channel}")
print()

# Test getMe
print("[1] Testing bot connection...")
try:
    r = httpx.get(f'https://api.telegram.org/bot{token}/getMe', timeout=10)
    data = r.json()
    if data.get('ok'):
        print(f"    OK! Bot: @{data['result']['username']}")
        print(f"    Name: {data['result']['first_name']}")
    else:
        print(f"    FAILED: {data}")
except Exception as e:
    print(f"    ERROR: {e}")

# Test sendMessage
print()
print("[2] Sending test message...")
try:
    r = httpx.post(
        f'https://api.telegram.org/bot{token}/sendMessage',
        json={
            'chat_id': channel,
            'text': 'Bot Test - OK!',
        },
        timeout=10,
    )
    data = r.json()
    if data.get('ok'):
        print(f"    OK! Message sent. ID: {data['result']['message_id']}")
    else:
        print(f"    FAILED: {data}")
except Exception as e:
    print(f"    ERROR: {e}")

print()
print("Done!")
