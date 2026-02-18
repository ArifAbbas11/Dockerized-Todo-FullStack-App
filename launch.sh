#!/bin/bash

# Todo App - Browser Launch Script
# This script helps you open the application in your default browser

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                                                              ║"
echo "║           🚀 Todo App - Browser Launch Helper 🚀            ║"
echo "║                                                              ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

# Check if containers are running
echo "Checking container status..."
if ! docker-compose ps | grep -q "Up"; then
    echo "❌ Containers are not running!"
    echo ""
    echo "Starting containers..."
    docker-compose up -d
    echo ""
    echo "Waiting for services to be ready..."
    sleep 10
fi

# Check backend health
echo "Checking backend health..."
if curl -s http://localhost:8001/health | grep -q "healthy"; then
    echo "✅ Backend is healthy"
else
    echo "⚠️ Backend may not be ready yet. Waiting..."
    sleep 5
fi

# Check frontend health
echo "Checking frontend health..."
if curl -s http://localhost:3000/api/health | grep -q "healthy"; then
    echo "✅ Frontend is healthy"
else
    echo "⚠️ Frontend may not be ready yet. Waiting..."
    sleep 5
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🌐 Application URLs:"
echo ""
echo "   Frontend:     http://localhost:3000"
echo "   Backend API:  http://localhost:8001"
echo "   API Docs:     http://localhost:8001/docs"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Detect OS and open browser
echo "Opening application in your default browser..."
echo ""

if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    if command -v xdg-open > /dev/null; then
        xdg-open http://localhost:3000 2>/dev/null &
        echo "✅ Browser opened (Linux)"
    elif command -v wslview > /dev/null; then
        # WSL
        wslview http://localhost:3000 2>/dev/null &
        echo "✅ Browser opened (WSL)"
    else
        echo "ℹ️ Please open http://localhost:3000 manually"
    fi
elif [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    open http://localhost:3000
    echo "✅ Browser opened (macOS)"
elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]]; then
    # Windows
    start http://localhost:3000
    echo "✅ Browser opened (Windows)"
else
    echo "ℹ️ Please open http://localhost:3000 manually"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📝 Quick Start:"
echo ""
echo "   1. Click 'Sign Up' to create an account"
echo "   2. Enter your email and password (min 8 characters)"
echo "   3. Start adding tasks with the '+' button"
echo "   4. Try the AI chatbot (floating button in bottom-right)"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "💡 Tips:"
echo ""
echo "   • Use dark mode toggle in the header"
echo "   • Filter tasks: All / Active / Completed"
echo "   • Search tasks with the search bar"
echo "   • Chat with AI: 'Create task to buy milk'"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🔧 Management Commands:"
echo ""
echo "   View logs:    docker-compose logs -f"
echo "   Restart:      docker-compose restart"
echo "   Stop:         docker-compose stop"
echo "   Status:       docker-compose ps"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "✨ Enjoy your Todo App! ✨"
echo ""
