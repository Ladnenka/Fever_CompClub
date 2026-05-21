@echo off
title Fever Club

if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] venv not found. Run: python -m venv venv
    pause
    exit /b 1
)

if not exist ".env" (
    echo [ERROR] .env not found. Create it with DATABASE_URL=...
    pause
    exit /b 1
)

call venv\Scripts\activate.bat
echo Starting server at http://localhost:8000
echo API docs at http://localhost:8000/api/docs
echo Press Ctrl+C to stop
echo.
python run.py
pause
