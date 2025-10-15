@echo off
REM Start the React frontend (Windows)

echo.
echo 🎨 Starting Knowledge Graph Dashboard Frontend...
echo.

cd frontend

REM Check if Node.js is installed
where node >nul 2>nul
if errorlevel 1 (
    echo ❌ Node.js not found!
    echo    Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

REM Check if node_modules exists
if not exist node_modules (
    echo 📦 Installing dependencies...
    call npm install
)

REM Start development server
echo 🌐 Starting React development server on http://localhost:3000
echo.

npm start
