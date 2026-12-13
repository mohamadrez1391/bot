@echo off
chcp 65001 >nul
title Start Bot with Docker

echo.
echo ========================================
echo  Starting Telegram Bot with Docker
echo ========================================
echo.

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo [INFO] Docker is not running or not in PATH.
    echo.
    echo Please:
    echo 1. Make sure Docker Desktop is running
    echo 2. Wait for the whale icon to turn green
    echo 3. Then run this script again
    echo.
    echo Opening Docker Desktop...
    start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    echo.
    echo Please wait 30 seconds for Docker to start, then run this script again.
    pause
    exit /b 1
)

echo [OK] Docker is running!
echo.

REM Navigate to project directory
cd /d "%~dp0"

REM Build and start containers
echo Building and starting containers...
docker compose up -d --build

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo  Bot Started Successfully!
    echo ========================================
    echo.
    echo  Web Server:    http://localhost:8000
    echo  Admin Panel:   http://localhost:8000/admin
    echo  Frontend:      http://localhost:3001
    echo.
    echo  Login: admin / admin123
    echo.
    echo  The bot will run 24/7!
    echo  To stop: docker compose down
    echo ========================================
) else (
    echo.
    echo [ERROR] Failed to start containers
    echo.
    echo Please check:
    echo 1. Docker Desktop is running
    echo 2. No other service is using ports 8000 or 3001
)

echo.
pause
