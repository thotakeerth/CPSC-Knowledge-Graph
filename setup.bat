@echo off
REM Setup script for Knowledge Graph Dashboard (Windows)

echo.
echo 🚀 Setting up CPSC Knowledge Graph Dashboard...
echo.

REM Check Python version
echo 📋 Checking Python version...
python --version
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

REM Create virtual environment
echo.
echo 🐍 Creating Python virtual environment...
python -m venv venv

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install Python dependencies
echo.
echo 📦 Installing Python dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM Check if .env exists
if not exist .env (
    echo.
    echo ⚙️  Creating .env file from template...
    copy .env.example .env
    echo ⚠️  Please edit .env file and add your Azure OpenAI credentials
) else (
    echo.
    echo ✅ .env file already exists
)

REM Setup frontend
echo.
echo 🎨 Setting up React frontend...
cd frontend

REM Check if Node.js is installed
where node >nul 2>nul
if errorlevel 1 (
    echo ⚠️  Node.js not found. Please install Node.js to run the frontend.
    echo    Download from: https://nodejs.org/
) else (
    echo 📦 Installing npm dependencies...
    call npm install
    echo ✅ Frontend dependencies installed
)

cd ..

echo.
echo ✅ Setup complete!
echo.
echo 📚 Next steps:
echo    1. Edit .env file with your Azure OpenAI credentials (if not already done)
echo    2. Run the backend: start_backend.bat
echo    3. Run the frontend: start_frontend.bat
echo    4. Open http://localhost:3000 in your browser
echo.
pause
