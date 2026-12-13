@echo off
chcp 65001 >nul
title Stop Bot

echo.
echo Stopping Telegram Bot...
echo.

REM Stop Docker containers if running
docker compose down 2>nul

REM Kill Python processes
taskkill /F /IM python.exe 2>nul

echo.
echo [OK] Bot stopped!
pause
