#!/bin/bash
# Start the FastAPI backend server

echo "🚀 Starting Knowledge Graph API Backend..."
echo ""

# Activate virtual environment
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo "   Please copy .env.example to .env and configure your Azure credentials"
    exit 1
fi

# Start server
echo "🌐 Starting FastAPI server on http://localhost:8000"
echo "📊 API Documentation available at http://localhost:8000/docs"
echo ""

cd backend/api
python server.py
