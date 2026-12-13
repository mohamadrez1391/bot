@echo off
chcp 65001 >nul
title Install Telegram Bot as Scheduled Task

echo.
echo ========================================
echo  Installing Bot as Windows Scheduled Task
echo ========================================
echo.

REM Create the task to run at startup
schtasks /create /tn "TelegramBotScheduler" /tr "cmd /c cd /d C:\Users\ASUS\Desktop\bot\backend && py -3.14 auto_scheduler.py" /sc onstart /ru SYSTEM /rl HIGHEST /f

if %errorlevel% equ 0 (
    echo [OK] Task created successfully!
    echo.
    echo The bot will now:
    echo - Start automatically when Windows starts
    echo - Run 24/7 in the background
    echo - Check news every 30 minutes
    echo - Send fact at 5 PM daily
    echo.
    echo To start it now: schtasks /run /tn "TelegramBotScheduler"
    echo To stop it: schtasks /end /tn "TelegramBotScheduler"
    echo To remove it: schtasks /delete /tn "TelegramBotScheduler" /f
) else (
    echo [ERROR] Failed to create task. Try running as Administrator.
)

echo.
pause
