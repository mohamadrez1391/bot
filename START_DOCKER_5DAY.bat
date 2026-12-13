@echo off
chcp 65001 >nul
title Telegram Bot - 5 Day Mode

echo.
echo ========================================
echo  Bot - حالت ۵ روزه
echo ========================================
echo.
echo  این سیستم:
echo  - ۵ روز بدون وقفه فعاله
echo  - خودکار ریستارت میشه
echo  - مانیتور ۲۴ ساعته داره
echo  - هر ۵ روز یکبار ریستارت کنید
echo.
echo ========================================
echo.

REM Check Docker
docker info >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not running!
    echo Please start Docker Desktop first.
    pause
    exit /b 1
)

echo [OK] Docker is running
echo.

cd /d "%~dp0"

echo [1/3] Building containers...
docker compose build

echo.
echo [2/3] Starting services...
docker compose up -d

echo.
echo [3/3] Verifying services...
timeout /t 10

docker compose ps

echo.
echo ========================================
echo  Bot is now running for 5 days!
echo ========================================
echo.
echo  Services:
echo  - Web: http://localhost:8000
echo  - Frontend: http://localhost:3001
echo  - Monitor: Running in background
echo.
echo  To stop: docker compose down
echo  To restart: docker compose restart
echo  To check status: docker compose ps
echo.
echo  After 5 days, restart your computer.
echo ========================================
echo.

pause
