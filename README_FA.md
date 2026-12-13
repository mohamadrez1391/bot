# راهنمای اجرای ربات تلگرام

## مشکل فعلی
پکیج‌های Python نصب نیستن. باید دستی نصبشون کنی.

## مراحل اجرا (خیلی ساده)

### مرحله ۱: باز کردن CMD
- کلید `Windows + R` رو بزن
- تایپ کن `cmd`
- Enter بزن

### مرحله ۲: رفتن به پوشه پروژه
```cmd
cd C:\Users\ASUS\Desktop\bot\backend
```

### مرحله ۳: نصب پکیج‌ها
```cmd
pip install -r requirements.txt
```

### مرحله ۴: راه‌اندازی دیتابیس
```cmd
python manage.py migrate --run-syncdb
```

### مرحله ۵: ساخت ادمین
```cmd
python manage.py shell -c "from django.contrib.auth.models import User; User.objects.create_superuser('admin', 'admin@example.com', 'admin123')"
```

### مرحله ۶: تست تلگرام
```cmd
python test_send_message.py
```

### مرحله ۷: اجرای سرور
```cmd
python manage.py runserver 0.0.0.0:8000
```

### مرحله ۸: اجرای ربات (پنجره جدید CMD)
```cmd
cd C:\Users\ASUS\Desktop\bot\backend
python run_bot.py
```

## دسترسی‌ها

| صفحه | آدرس |
|------|------|
| داشبورد | http://localhost:8000 |
| ادمین | http://localhost:8000/admin |
| API Docs | http://localhost:8000/api/docs/ |

## ورود
- نام کاربری: `admin`
- رمز عبور: `admin123`

## مشکلات رایج

### اگه pip کار نکرد:
```cmd
python -m pip install -r requirements.txt
```

### اگه Python پیدا نشد:
1. Python رو نصب کن از: https://www.python.org/downloads/
2. موقع نصب تیک "Add Python to PATH" رو بزن

### اگه تلگرام پیام نداد:
1. مطمئن شو ربات به کانال ادمینه
2. توکن ربات رو چک کن توی فایل `.env`
