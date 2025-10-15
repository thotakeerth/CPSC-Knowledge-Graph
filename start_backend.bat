@echo off
REM Start the FastAPI backend server (Windows)

echo.
echo 🚀 Starting Knowledge Graph API Backend...
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if .env exists
if not exist .env (
    echo ❌ .env file not found!
    echo    Please copy .env.example to .env and configure your Azure credentials
    pause
    exit /b 1
)

REM Start server
echo 🌐 Starting FastAPI server on http://localhost:8000
echo 📊 API Documentation available at http://localhost:8000/docs
echo.

cd backend\api
python server.py
