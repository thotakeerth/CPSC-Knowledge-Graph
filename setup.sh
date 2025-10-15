#!/bin/bash
# Setup script for Knowledge Graph Dashboard

echo "🚀 Setting up CPSC Knowledge Graph Dashboard..."
echo ""

# Check Python version
echo "📋 Checking Python version..."
python --version
if [ $? -ne 0 ]; then
    echo "❌ Python not found. Please install Python 3.8 or higher."
    exit 1
fi

# Create virtual environment
echo ""
echo "🐍 Creating Python virtual environment..."
python -m venv venv

# Activate virtual environment
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Install Python dependencies
echo ""
echo "📦 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check if .env exists
if [ ! -f .env ]; then
    echo ""
    echo "⚙️  Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file and add your Azure OpenAI credentials"
else
    echo ""
    echo "✅ .env file already exists"
fi

# Setup frontend
echo ""
echo "🎨 Setting up React frontend..."
cd frontend

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "⚠️  Node.js not found. Please install Node.js to run the frontend."
    echo "   Download from: https://nodejs.org/"
else
    echo "📦 Installing npm dependencies..."
    npm install
    echo "✅ Frontend dependencies installed"
fi

cd ..

echo ""
echo "✅ Setup complete!"
echo ""
echo "📚 Next steps:"
echo "   1. Edit .env file with your Azure OpenAI credentials (if not already done)"
echo "   2. Run the backend: ./start_backend.sh"
echo "   3. Run the frontend: ./start_frontend.sh"
echo "   4. Open http://localhost:3000 in your browser"
echo ""
