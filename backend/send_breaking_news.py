#!/usr/bin/env python
"""Send breaking news - Limited to important news only"""
import httpx
import random
from datetime import datetime

token = '8915282363:AAED0reFfqxXzkHT3R9VUDhTQz7Tl4joORQ'
channel = '@M_KH_Digit'

# Important news templates (only major news)
NEWS = [
    {
        "text": """🔥 خبر فوری | هوش مصنوعی

🤖 اپل از تراشه هوش مصنوعی اختصاصی خود رونمایی کرد!

📝 اپل در رویداد WWDC از تراشه M4 با واحد پردازش هوش مصنوعی اختصاصی رونمایی کرد. این تراشه قادر به پردازش ۳۸ تریلیون عملیات در ثانیه است.

⚡ نکات کلیدی:
🔹 سرعت ۲ برابر نسبت به M3
🔹 مصرف انرژی ۳۰٪ کمتر
🔹 پشتیبانی از مدل‌های زبانی بزرگ

💬 نظر شما چیه؟

#اپل #تراشه #هوش_مصنوعی""",
        "image": "https://images.unsplash.com/photo-1611532736597-de2d4265fba3?w=1200"
    },
    {
        "text": """🔥 خبر فوری | تکنولوژی

📱 سامسونگ گوشی تاشوی جدید خود را معرفی کرد!

📝 سامسونگ Galaxy Z Fold 6 با صفحه‌نمایش ۷.۶ اینچی و دوربین ۲۰۰ مگاپیکسلی عرضه شد.

⚡ ویژگی‌های جدید:
🔹 طراحی باریک‌تر و سبک‌تر
🔹 باتری ۵۰۰۰ میلی‌آمپری
🔹 دوربین بهبودیافته در نور کم

💬 آیا این گوشی رو می‌خرید?

#سامسونگ #گالاکسی #گوشی_تاشو""",
        "image": "https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=1200"
    },
    {
        "text": """🔥 خبر فوری | برنامه‌نویسی

💻 جاوا اسکریپت همچنان محبوب‌ترین زبان برنامه‌نویسی شد!

📝 بر اساس آمار TIOBE، جاوا اسکریپت برای هشتمین سال متوالی در صدر محبوب‌ترین زبان‌های برنامه‌نویسی قرار گرفت.

⚡ آمار جالب:
🔹 ۶۹٪ توسعه‌دهندگان از جاوا اسکریپت استفاده می‌کنند
🔹 متوسط درآمد: ۱۱۵,۰۰۰ دلار در سال
🔹 رشد ۱۲٪ نسبت به سال قبل

💬 شما با جاوا اسکریپت کار می‌کنید?

#جاوااسکریپت #برنامه_نویسی #وب""",
        "image": "https://images.unsplash.com/photo-1627398242454-45a1465c2479?w=1200"
    },
    {
        "text": """🔥 خبر فوری | گیمینگ

🎮 پلی‌استیشن ۶ رسماً معرفی شد!

📝 سونی از کنسول نسل بعدی خود با نام پلی‌استیشن ۶ رونمایی کرد که دارای پردازنده AMD و حافظه SSD ۲ ترابایتی است.

⚡ مشخصات:
🔹 کیفیت ۸K
🔹 نرخ فریم ۱۲۰
🔹 قیمت احتمالی: ۵۹۹ دلار

💬 منتظر پلی‌استیشن ۶ هستید?

#پلی_استیشن #سونی #گیمینگ""",
        "image": "https://images.unsplash.com/photo-1606144042614-b2417e99c4e3?w=1200"
    },
]

# Track last news time to avoid spam
last_news_hour = None

def send_news():
    """Send important news"""
    global last_news_hour

    current_hour = datetime.now().hour

    # Only send news at specific hours (9, 14, 20)
    if current_hour not in [9, 14, 20]:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Not time for news yet. Next at 9, 14, or 20.")
        return

    # Don't send twice in the same hour
    if last_news_hour == current_hour:
        return

    print(f"[{datetime.now().strftime('%H:%M:%S')}] Sending breaking news...")

    news = random.choice(NEWS)

    try:
        r = httpx.post(
            f'https://api.telegram.org/bot{token}/sendPhoto',
            json={
                "chat_id": channel,
                "photo": news["image"],
                "caption": news["text"],
            },
            timeout=30,
        )
        data = r.json()
        if data.get('ok'):
            print(f"[OK] News sent! Message ID: {data['result']['message_id']}")
            last_news_hour = current_hour
        else:
            print(f"[ERROR] {data}")
    except Exception as e:
        print(f"[ERROR] {e}")

if __name__ == "__main__":
    send_news()
