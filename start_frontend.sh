#!/bin/bash
# Start the React frontend

echo "🎨 Starting Knowledge Graph Dashboard Frontend..."
echo ""

cd frontend

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js not found!"
    echo "   Please install Node.js from https://nodejs.org/"
    exit 1
fi

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
fi

# Start development server
echo "🌐 Starting React development server on http://localhost:3000"
echo ""

npm start
