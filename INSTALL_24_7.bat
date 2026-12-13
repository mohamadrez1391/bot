@echo off
chcp 65001 >nul
title Install Bot as 24/7 Service

echo.
echo ========================================
echo  Install Bot as 24/7 Windows Service
echo ========================================
echo.
echo  This will install the bot to run:
echo  - 24 hours a day
echo  - 7 days a week
echo  - Auto start with Windows
echo  - Auto restart if crashed
echo.
echo ========================================
echo.

REM Create the scheduler task
schtasks /create /tn "TelegramBot24x7" /tr "cmd /c cd /d C:\Users\ASUS\Desktop\bot\backend && py -3.14 auto_scheduler.py" /sc onstart /ru SYSTEM /rl HIGHEST /f

if %errorlevel% equ 0 (
    echo [OK] Task installed successfully!
) else (
    echo [ERROR] Failed to install task.
    echo Please run this file as Administrator.
    pause
    exit /b 1
)

REM Also create a startup shortcut
echo Creating startup shortcut...
powershell -Command "$ws = New-Object -ComObject WScript.Shell; $s = $ws.CreateShortcut('$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup\TelegramBot.lnk'); $s.TargetPath = 'cmd.exe'; $s.Arguments = '/c cd /d C:\Users\ASUS\Desktop\bot\backend && py -3.14 auto_scheduler.py'; $s.Save()"

echo.
echo ========================================
echo  Installation Complete!
echo ========================================
echo.
echo  The bot will now:
echo  - Start automatically with Windows
echo  - Run 24/7 in background
echo  - Check news every 30 minutes
echo  - Send fact daily at 5 PM
echo.
echo  To start now: schtasks /run /tn "TelegramBot24x7"
echo  To stop: schtasks /end /tn "TelegramBot24x7"
echo  To remove: schtasks /delete /tn "TelegramBot24x7" /f
echo.
echo ========================================
echo.

REM Start the task now
echo Starting bot now...
schtasks /run /tn "TelegramBot24x7"

echo.
echo [OK] Bot is now running!
echo.
pause
