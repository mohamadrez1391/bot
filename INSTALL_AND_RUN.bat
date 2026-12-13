@echo off
chcp 65001 >nul
title Telegram Bot - Installation & Run

echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║     Telegram Bot - Quick Setup & Run               ║
echo ╚══════════════════════════════════════════════════════╝
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found! Please install Python 3.10+
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python found
echo.

REM Navigate to backend
cd /d "%~dp0backend"

REM Create virtual environment
if not exist "venv" (
    echo [1/6] Creating virtual environment...
    python -m venv venv
    echo [OK] Virtual environment created
) else (
    echo [1/6] Virtual environment already exists
)

REM Activate venv
echo [2/6] Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo [3/6] Installing dependencies (this may take a few minutes)...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] Dependencies installed

REM Run migrations
echo [4/6] Setting up database...
python manage.py migrate --run-syncdb
echo [OK] Database ready

REM Create admin user
echo [5/6] Creating admin user...
python manage.py shell -c "from django.contrib.auth.models import User; User.objects.filter(username='admin').exists() or User.objects.create_superuser('admin', 'admin@example.com', 'admin123')"
echo [OK] Admin user ready (admin / admin123)

echo [6/6] Starting services...
echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║  SETUP COMPLETE!                                    ║
echo ║                                                      ║
echo ║  Dashboard: http://localhost:8000                    ║
echo ║  Admin:     http://localhost:8000/admin              ║
echo ║  Login:     admin / admin123                         ║
echo ║  API Docs:  http://localhost:8000/api/docs/          ║
echo ╚══════════════════════════════════════════════════════╝
echo.
echo Starting Django server...
echo (Press CTRL+C to stop)
echo.

REM Start Django server
python manage.py runserver 0.0.0.0:8000
