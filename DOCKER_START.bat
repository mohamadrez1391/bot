@echo off
chcp 65001 >nul
title Telegram Bot - Docker Start

echo.
echo ========================================
echo  Starting Telegram Bot with Docker
echo ========================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed!
    echo.
    echo Please install Docker Desktop from:
    echo https://www.docker.com/products/docker-desktop/
    echo.
    pause
    exit /b 1
)

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not running!
    echo Please start Docker Desktop first.
    pause
    exit /b 1
)

echo [OK] Docker is installed and running
echo.

REM Start services
echo Starting services...
docker-compose up -d

echo.
echo ========================================
echo  Services Started!
echo ========================================
echo.
echo  Web Server:    http://localhost:8000
echo  Admin Panel:   http://localhost:8000/admin
echo  Frontend:      http://localhost:3001
echo.
echo  Login: admin / admin123
echo.
echo  To stop: docker-compose down
echo  To view logs: docker-compose logs -f
echo ========================================
echo.

pause
