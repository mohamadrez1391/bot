# اجرای ربات با Docker

## پیش‌نیازها

1. **Docker Desktop** را نصب کنید:
   - دانلود: https://www.docker.com/products/docker-desktop/
   - نصب و اجرا کنید

## اجرای سریع

### ۱. شروع ربات
فایل `DOCKER_START.bat` را دابل کلیک کنید

### ۲. مشاهده ربات
- **پنل مدیریت:** http://localhost:8000
- **فرانت‌اند:** http://localhost:3001
- **ورود:** admin / admin123

### ۳. توقف ربات
فایل `DOCKER_STOP.bat` را دابل کلیک کنید

## دستورات Docker

```bash
# شروع همه سرویس‌ها
docker-compose up -d

# مشاهده لاگ‌ها
docker-compose logs -f

# توقف همه سرویس‌ها
docker-compose down

# ریستارت
docker-compose restart

# مشاهده سرویس‌های فعال
docker-compose ps
```

## سرویس‌ها

| سرویس | پورت | توضیح |
|-------|------|-------|
| web | 8000 | سرور Django |
| scheduler | - | زمان‌بند اخبار و فکت |
| frontend | 3001 | رابط کاربری React |

## مزایای Docker

- ✅ **۲۴ ساعت فعال** - ربات همیشه اجراست
- ✅ **خودکار شروع** - با روشن شدن سرور شروع میشه
- ✅ **ایزوله** - مشکلی با سیستم ایجاد نمیکنه
- ✅ **قابل حمل** - روی هر سیستمی اجرا میشه
- ✅ **管理 آسان** - با چند دستور ساده مدیریت میشه

## عیب‌یابی

### Docker اجرا نمیشه
- مطمئن شوید Docker Desktop نصب و اجراست
- کامپیوتر را ریستارت کنید

### پورت اشغاله
```bash
# پورت 8000
netstat -ano | findstr :8000
taskkill /PID <شماره پروسس> /F

# پورت 3001
netstat -ano | findstr :3001
taskkill /PID <شماره پروسس> /F
```

### حذف کامل
```bash
docker-compose down -v
docker system prune
```
