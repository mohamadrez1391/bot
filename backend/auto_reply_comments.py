#!/usr/bin/env python
"""Auto reply to comments using AI - Fixed version"""
import httpx
import time
import random
from datetime import datetime

token = '8915282363:AAED0reFfqxXzkHT3R9VUDhTQz7Tl4joORQ'
channel_id = -1003292535507  # Channel numeric ID

# Store processed message IDs
processed_messages = set()

# AI Reply templates based on keywords
REPLIES = {
    # Questions
    'چیست': '🤖 این یک سیستم هوش مصنوعی برای مدیریت کانال تلگرام است.',
    'چطور': '⚡ از هوش مصنوعی برای تولید محتوا استفاده می‌کنیم.',
    'چیه': '🤖 ربات هوش مصنوعی هست که پست تولید می‌کنه.',
    'کجاست': '📍 ربات روی سرور اجرا می‌شه و ۲۴ ساعت فعاله.',
    'چه کاری': '🔧 اخبار جمع‌آوری، محتوا تولید و پست منتشر می‌کنه.',
    'کی': '⏰ ربات ۲۴ ساعت فعاله و خودکار کار می‌کنه.',
    'چرا': '💡 برای اینکه محتوای باکیفیت و منظم تولید بشه.',

    # Positive feedback
    'عالی': '❤️ ممنون از لطف شما! هر روز بهتر می‌شویم.',
    'خوبه': '🙏 ممنون! نظر شما ارزشمنده.',
    'ممنون': '🌟 خواهش می‌کنم! امیدواریم مفید باشه.',
    'آفرین': '💪 متشکریم! تلاشمون ادامه داره.',
    'مرسی': '✨ خواهش می‌کنم! ممنون از حمایتتون.',
    'مچکریم': '❤️ لطف دارید! ما در خدمتیم.',

    # Negative feedback
    'بد': '😔 متأسفیم! نظر شما رو اصلاح می‌کنیم.',
    'خراب': '🔧 در حال رفع مشکل هستیم.',
    'مشکل': '⚠️ لطفاً بیشتر توضیح بدید تا بررسی کنیم.',

    # Tech keywords
    'پایتون': '🐍 پایتون محبوب‌ترین زبان برای AI و علم داده است.',
    'هوش مصنوعی': '🤖 AI آینده تکنولوژی رو متحول می‌کنه.',
    'تکنولوژی': '💻 تکنولوژی دائماً در حال پیشرفت است.',
    'برنامه': '👨‍💻 برنامه‌نویسی مهارت ارزشمندیه.',
    'گوگل': '🔍 گوگل هر روز محصولات جدیدی معرفی می‌کنه.',
    'اپل': '🍎 اپل همیشه در نوآوری پیشگام بوده.',
    'مایکروسافت': '💼 مایکروسافت غول تکنولوژی جهانه.',

    # Emojis
    '❤️': '❤️ ممنون از عشق شما!',
    '🔥': '🔥 ممنون! انرژی مثبت شما عالیه!',
    '👏': '👏 ممنون! لطف دارید!',
    '💯': '💯 ممنون! ۱۰۰٪ تلاش می‌کنیم!',
}

DEFAULT_REPLIES = [
    '🤖 ممنون از کامنت شما! ما سعی می‌کنیم محتوای مفیدی ارائه بدیم.',
    '💬 نظر شما مهمه! ممنون از بازخوردتون.',
    '🙏 متشکریم! امیدواریم از محتوامون لذت ببرید.',
    '✨ ممنون! ما هر روز بهتر می‌شویم.',
    '❤️ لطف شما بزرگترین انگیزه ماست!',
    '🌟 عالیه! ممنون که همراه ما هستید.',
    '💪 ممنون! تلاشمون برای شما ادامه داره.',
    '🎯 ممنون! هدف ما ارائه بهترین محتواست.',
]

def get_reply(text):
    """Generate appropriate reply based on comment text"""
    text_lower = text.lower()

    # Check for specific keywords
    for keyword, reply in REPLIES.items():
        if keyword in text_lower:
            return reply

    # Return random default reply
    return random.choice(DEFAULT_REPLIES)

def check_and_reply():
    """Check for new comments and reply to them"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Checking for comments...")

    try:
        # Get recent messages
        r = httpx.get(
            f'https://api.telegram.org/bot{token}/getUpdates',
            params={
                'limit': 50,
                'allowed_updates': '["message","channel_post"]',
            },
            timeout=30,
        )
        data = r.json()

        if not data.get('ok'):
            print("  [ERROR] Failed to get updates")
            return

        for update in data['result']:
            message = update.get('message')
            if not message:
                continue

            msg_id = message.get('message_id')
            chat = message.get('chat', {})
            chat_id = chat.get('id')
            text = message.get('text', '')

            # Skip if no text or already processed
            if not text or msg_id in processed_messages:
                continue

            # Check if this is a reply to a message (comment)
            reply_to = message.get('reply_to_message')
            if reply_to:
                # This is a comment/reply
                original_chat = reply_to.get('chat', {})

                # Check if original message is from our channel
                if original_chat.get('id') == channel_id or original_chat.get('username') == 'm_kh_digit':
                    print(f"  Found comment: {text[:50]}...")

                    # Generate reply
                    reply_text = get_reply(text)

                    # Send reply
                    r = httpx.post(
                        f'https://api.telegram.org/bot{token}/sendMessage',
                        json={
                            'chat_id': chat_id,
                            'text': reply_text,
                            'reply_to_message_id': msg_id,
                        },
                        timeout=30,
                    )
                    result = r.json()

                    if result.get('ok'):
                        print(f"  [OK] Replied successfully!")
                    else:
                        print(f"  [ERROR] Reply failed: {result.get('description', 'Unknown error')}")

                    processed_messages.add(msg_id)
                    time.sleep(1)  # Rate limiting

            # Also check if it's in a supergroup (discussion group)
            elif chat.get('type') == 'supergroup':
                # Check if message is recent (last 5 minutes)
                msg_time = message.get('date', 0)
                current_time = time.time()
                if current_time - msg_time < 300:  # 5 minutes
                    print(f"  Found group message: {text[:50]}...")

                    reply_text = get_reply(text)

                    r = httpx.post(
                        f'https://api.telegram.org/bot{token}/sendMessage',
                        json={
                            'chat_id': chat_id,
                            'text': reply_text,
                            'reply_to_message_id': msg_id,
                        },
                        timeout=30,
                    )
                    result = r.json()

                    if result.get('ok'):
                        print(f"  [OK] Replied to group message!")
                    else:
                        print(f"  [ERROR] {result.get('description', 'Unknown error')}")

                    processed_messages.add(msg_id)
                    time.sleep(1)

    except Exception as e:
        print(f"  [ERROR] {e}")

def main():
    """Main loop"""
    print("=" * 50)
    print("Comment Auto-Reply Bot (Fixed)")
    print("=" * 50)
    print("Monitoring for comments...")
    print("Press Ctrl+C to stop")
    print("=" * 50)

    while True:
        check_and_reply()
        time.sleep(5)  # Check every 5 seconds

if __name__ == "__main__":
    main()
