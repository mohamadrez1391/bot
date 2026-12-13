@echo off
chcp 65001 >nul
title Telegram Bot - Test

cd /d "%~dp0backend"

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║  Testing Telegram Bot Connection...                 ║
echo ╚══════════════════════════════════════════════════════╝
echo.

python manage.py shell -c "
import os
import httpx

token = os.getenv('BOT_TOKEN', '8915282363:AAED0reFfqxXzkHT3R9VUDhTQz7Tl4joORQ')
channel = os.getenv('CHANNEL_ID', '@M_KH_Digit')

print('Testing Telegram Bot API...')
print(f'Token: {token[:20]}...')
print(f'Channel: {channel}')
print()

# Test bot connection
try:
    resp = httpx.get(f'https://api.telegram.org/bot{token}/getMe', timeout=10)
    data = resp.json()
    if data.get('ok'):
        bot = data['result']
        print(f'[OK] Bot connected: @{bot.get(\"username\")}')
        print(f'     Name: {bot.get(\"first_name\")}')
    else:
        print(f'[ERROR] Bot connection failed: {data}')
except Exception as e:
    print(f'[ERROR] {e}')

print()

# Test sending message
print('Sending test message to channel...')
try:
    resp = httpx.post(
        f'https://api.telegram.org/bot{token}/sendMessage',
        json={
            'chat_id': channel,
            'text': '🤖 Bot Test - Connection Successful!\n\nThis is an automated test message.',
            'parse_mode': 'HTML',
        },
        timeout=10,
    )
    data = resp.json()
    if data.get('ok'):
        print(f'[OK] Message sent! Message ID: {data[\"result\"][\"message_id\"]}')
        print(f'     Check your channel: {channel}')
    else:
        print(f'[ERROR] Failed to send: {data}')
except Exception as e:
    print(f'[ERROR] {e}')

print()
print('Test complete!')
pause
"
