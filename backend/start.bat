@echo off
echo ========================================
echo  Telegram Bot - Starting All Services
echo ========================================

REM Activate virtual environment if exists
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

REM Run migrations
echo.
echo [1/4] Running database migrations...
python manage.py migrate --run-syncdb

REM Create superuser if needed
echo.
echo [2/4] Creating admin user (if needed)...
echo from django.contrib.auth.models import User; User.objects.filter(username='admin').exists() or User.objects.create_superuser('admin', 'admin@example.com', 'admin123') | python manage.py shell

REM Start Django server
echo.
echo [3/4] Starting Django server on port 8000...
start "Django Server" cmd /c "python manage.py runserver 0.0.0.0:8000"

REM Start Bot Scheduler
echo.
echo [4/4] Starting Bot Scheduler...
echo.
echo ========================================
echo  Services Started!
echo ========================================
echo  Dashboard: http://localhost:8000
echo  Admin:     http://localhost:8000/admin
echo  Login:     admin / admin123
echo ========================================
echo.
python run_bot.py
