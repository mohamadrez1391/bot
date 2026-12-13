#!/usr/bin/env python
"""Send a test post to Telegram using AI"""
import os
import sys
from pathlib import Path

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, str(Path(__file__).parent))

import django
django.setup()

import httpx

print("=" * 50)
print("Sending AI test post to Telegram...")
print("=" * 50)

# Telegram credentials
token = '8915282363:AAED0reFfqxXzkHT3R9VUDhTQz7Tl4joORQ'
channel = '@M_KH_Digit'

# Post content (AI generated style) - in Farsi
post_text = """\U0001F916 هوش مصنوعی در ۲۰۲۴

امروز می‌خوایم درباره آخرین پیشرفت‌های هوش مصنوعی صحبت کنیم.

\U0001F4CA آمار جالب:
• ۸۵٪ شرکت‌ها از AI استفاده می‌کنن
• ۳ برابر افزایش بهره‌وری
• کاهش ۴۰٪ هزینه‌ها

\U0001F4A1 نکات کلیدی:
۱. یادگیری ماشین در همه صنایع
۲. خودکارسازی فرآیندها
۳. تحلیل داده‌های پیچیده

\U0001F52E آینده چه می‌گه؟
AI قراره زندگی ما رو متحول کنه. از پزشکی گرفته تا آموزش، همه جا حضور داره.

\U0001F4AC نظر شما چیه؟ AI چه تأثیری روی کار شما گذاشته؟

#هوش_مصنوعی #AI #تکنولوژی #فناوری"""

print("\n[1] Sending post to channel...")
try:
    r = httpx.post(
        f'https://api.telegram.org/bot{token}/sendMessage',
        json={
            'chat_id': channel,
            'text': post_text,
        },
        timeout=30,
    )
    data = r.json()
    if data.get('ok'):
        msg_id = data['result']['message_id']
        print("    [OK] Post sent successfully!")
        print(f"    Message ID: {msg_id}")
        print(f"    Channel: {channel}")
        print("\nPost content:")
        print("-" * 40)
        print(post_text)
        print("-" * 40)
    else:
        print(f"    [ERROR] {data}")
except Exception as e:
    print(f"    [ERROR] {e}")

print("\n" + "=" * 50)
print("Test completed!")
print("=" * 50)
