@echo off
chcp 65001 >nul
title Telegram Bot - Docker Stop

echo.
echo Stopping Telegram Bot...
docker-compose down

echo.
echo [OK] All services stopped!
pause
