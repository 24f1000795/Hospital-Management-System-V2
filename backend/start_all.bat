@echo off
echo ============================================
echo Hospital Management System - Quick Start
echo ============================================
echo.

REM Check if we're in the backend directory
if not exist "app.py" (
    echo Error: Please run this script from the backend directory
    pause
    exit /b 1
)

echo Starting Redis Server...
start "Redis Server" cmd /k redis-server

timeout /t 2 /nobreak >nul

echo.
echo Starting Flask Backend...
start "Flask Backend" cmd /k "venv\Scripts\activate && python app.py"

timeout /t 2 /nobreak >nul

echo.
echo Starting Celery Worker...
start "Celery Worker" cmd /k "venv\Scripts\activate && celery -A celery_worker.celery worker --loglevel=info --pool=solo"

timeout /t 2 /nobreak >nul

echo.
echo Starting Celery Beat...
start "Celery Beat" cmd /k "venv\Scripts\activate && celery -A celery_worker.celery beat --loglevel=info"

timeout /t 2 /nobreak >nul

echo.
echo Starting Frontend...
start "Vue Frontend" cmd /k "cd ..\frontend && npm run dev"

echo.
echo ============================================
echo All services started!
echo ============================================
echo.
echo Redis Server: Running on port 6379
echo Flask Backend: http://localhost:5000
echo Vue Frontend: http://localhost:5173
echo.
echo Press any key to stop all services...
pause >nul

echo.
echo Stopping all services...
taskkill /FI "WindowTitle eq Redis Server*" /T /F >nul 2>&1
taskkill /FI "WindowTitle eq Flask Backend*" /T /F >nul 2>&1
taskkill /FI "WindowTitle eq Celery Worker*" /T /F >nul 2>&1
taskkill /FI "WindowTitle eq Celery Beat*" /T /F >nul 2>&1
taskkill /FI "WindowTitle eq Vue Frontend*" /T /F >nul 2>&1

echo All services stopped.
pause