@echo off
title Fever Club - Setup

echo === Fever Club Setup ===
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Install from https://python.org
    pause
    exit /b 1
)

echo [1/3] Python OK

if not exist "venv" (
    echo [2/3] Creating venv...
    python -m venv venv
) else (
    echo [2/3] venv already exists
)

echo [3/3] Installing dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt

if not exist ".env" (
    copy .env.example .env >nul
    echo.
    echo [DONE] Edit .env and set your DATABASE_URL
) else (
    echo .env already exists
)

echo.
echo Setup complete! Now run start.bat
pause
