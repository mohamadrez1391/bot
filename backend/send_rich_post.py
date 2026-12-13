#!/usr/bin/env python
"""Send a rich post with image to Telegram"""
import os
import sys
from pathlib import Path

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, str(Path(__file__).parent))

import django
django.setup()

import httpx

print("Sending rich post with image...")

token = '8915282363:AAED0reFfqxXzkHT3R9VUDhTQz7Tl4joORQ'
channel = '@M_KH_Digit'

# Rich post content
post_text = """🤖✋ گوگل روش جدیدی برای تشخیص انسان از ربات معرفی کرد!

😳 دوران انتخاب چراغ راهنمایی و گذرگاه عابر پیاده شاید به پایان خود نزدیک شده باشد.

🔥 گوگل قابلیت جدیدی را برای reCAPTCHA آزمایش می‌کند که از کاربران می‌خواهد برای اثبات انسان بودن، دست خود را مقابل دوربین حرکت دهند.

⚡ این سیستم چگونه کار می‌کند؟

📹 کاربر باید دسترسی دوربین را فعال کند.
✋ سپس یک یا چند حرکت ساده با دست انجام دهد.
🧠 سیستم ۲۱ نقطه از مفاصل و انگشتان دست را تحلیل می‌کند.
✅ در صورت تأیید، کاربر به‌عنوان انسان شناسایی می‌شود.

🔥 گوگل می‌گوید دلیل این تغییر، پیشرفت شدید هوش مصنوعی و ربات‌هایی است که اکنون بسیاری از CAPTCHAهای قدیمی را به‌راحتی حل می‌کنند.

⚠️ البته این روش از همین حالا بحث‌برانگیز شده است.

❌ برخی کاربران نگران حریم خصوصی هستند.
❌ بعضی کارشناسان معتقدند ربات‌های پیشرفته نیز در آینده می‌توانند چنین آزمون‌هایی را دور بزنند.
❌ گروهی نیز می‌گویند وابستگی به دوربین برای همه کاربران مناسب نیست.

✅ گوگل اعلام کرده ویدئوها فقط برای تأیید استفاده می‌شوند، صدا ضبط نمی‌شود و فایل ویدئویی پس از پایان فرایند حذف خواهد شد.

💬 نظر شما درباره این روش جدید چیه؟

#گوگل #reCAPTCHA #هوش_مصنوعی #امنیت #تکنولوژی"""

# Image URL (using a placeholder tech image)
image_url = "https://images.unsplash.com/photo-1677442136019-21780ecad995?w=1200"

print("\n[1] Sending post with image...")
try:
    r = httpx.post(
        f'https://api.telegram.org/bot{token}/sendPhoto',
        json={
            'chat_id': channel,
            'photo': image_url,
            'caption': post_text,
        },
        timeout=60,
    )
    data = r.json()
    if data.get('ok'):
        msg_id = data['result']['message_id']
        print("    [OK] Post with image sent successfully!")
        print(f"    Message ID: {msg_id}")
        print(f"    Channel: {channel}")
    else:
        print(f"    [ERROR] {data}")
except Exception as e:
    print(f"    [ERROR] {e}")

print("\nDone!")
