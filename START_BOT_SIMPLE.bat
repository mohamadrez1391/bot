@echo off
chcp 65001 >nul
title Start Bot - Full Features

echo.
echo ========================================
echo  Starting Telegram Bot (Full Features)
echo ========================================
echo.
echo  Features:
echo  - Auto news posting
echo  - Daily fact at 5 PM
echo  - Auto reply to comments
echo  - 24/7 operation
echo.
echo ========================================
echo.

cd /d "%~dp0backend"

REM Start backend
echo [1/2] Starting Django server...
start "Django Server" cmd /k "py -3.14 manage.py runserver 0.0.0.0:8000"

echo.
echo Waiting for server to start...
timeout /t 3

REM Start scheduler with all features
echo [2/2] Starting scheduler with auto-reply...
start "Bot Scheduler (News + Comments)" cmd /k "py -3.14 auto_scheduler.py"

echo.
echo ========================================
echo  Bot Started with All Features!
echo ========================================
echo.
echo  Web Server:    http://localhost:8000
echo  Admin Panel:   http://localhost:8000/admin
echo  Login: admin / admin123
echo.
echo  Active Features:
echo  - News: Every 30 minutes
echo  - Fact: Daily at 5 PM
echo  - Comments: Auto-reply
echo.
echo  Bot will run as long as windows are open.
echo  To stop: Close both windows or run STOP_BOT.bat
echo ========================================
echo.

pause
