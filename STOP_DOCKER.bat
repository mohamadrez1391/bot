@echo off
chcp 65001 >nul
title Stop Bot

echo.
echo Stopping Telegram Bot...
echo.

cd /d "%~dp0"
docker compose down

echo.
echo [OK] Bot stopped!
pause
