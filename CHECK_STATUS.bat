@echo off
chcp 65001 >nul
title Bot Status

echo.
echo ========================================
echo  Bot Status
echo ========================================
echo.

cd /d "%~dp0"
docker compose ps

echo.
echo ========================================
echo  Container Logs:
echo ========================================
echo.

echo --- Web Server ---
docker compose logs --tail=5 web
echo.

echo --- Scheduler ---
docker compose logs --tail=5 scheduler
echo.

echo --- Monitor ---
docker compose logs --tail=5 monitor
echo.

pause
