@echo off
chcp 65001 >nul
title Install Docker Desktop

echo.
echo ========================================
echo  Installing Docker Desktop
echo ========================================
echo.

REM Check if Docker is already installed
docker --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Docker is already installed!
    docker --version
    echo.
    echo Starting Docker...
    start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    echo.
    echo Waiting for Docker to start...
    timeout /t 10
    goto :start_bot
)

echo [1/3] Downloading Docker Desktop...
echo Please wait...

REM Download Docker Desktop installer
powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe' -OutFile '%TEMP%\DockerDesktopInstaller.exe'}"

if not exist "%TEMP%\DockerDesktopInstaller.exe" (
    echo [ERROR] Download failed!
    echo.
    echo Please download manually from:
    echo https://www.docker.com/products/docker-desktop/
    echo.
    pause
    exit /b 1
)

echo [2/3] Installing Docker Desktop...
echo This may take a few minutes...
echo.

"%TEMP%\DockerDesktopInstaller.exe" install --quiet

echo [3/3] Starting Docker Desktop...
start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"

echo.
echo Waiting for Docker to start (30 seconds)...
timeout /t 30

:start_bot
echo.
echo ========================================
echo  Starting Telegram Bot
echo ========================================
echo.

cd /d "%~dp0"
docker-compose up -d

echo.
echo ========================================
echo  Setup Complete!
echo ========================================
echo.
echo  Web Server:    http://localhost:8000
echo  Admin Panel:   http://localhost:8000/admin
echo  Frontend:      http://localhost:3001
echo.
echo  Login: admin / admin123
echo.
echo  Bot is now running 24/7!
echo ========================================
echo.

pause
