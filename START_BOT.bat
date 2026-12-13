@echo off
chcp 65001 >nul
title Telegram Bot - Scheduler

cd /d "%~dp0backend"

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

echo.
echo Starting Bot Scheduler...
echo (Press CTRL+C to stop)
echo.

python run_bot.py
