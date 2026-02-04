@echo off
REM Check if .env file exists
if not exist .env (
    echo ⚠️  .env file not found. Creating a default one...
    copy /Y .env.example .env >nul
    echo Please update the .env file with your configuration and run this script again.
    pause
    exit /b 1
)

REM Set environment variables
set PYTHONUNBUFFERED=1

REM Start the FastAPI server with auto-reload
echo 🚀 Starting AI Web Testing Tool...
uvicorn main:app --reload --host 0.0.0.0 --port 8000

pause
