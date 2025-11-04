#!/bin/bash
set -e

echo "=========================================="
echo "Website Schema Extractor - Setup"
echo "=========================================="
echo ""

# Create a virtual environment if it doesn't exist
echo "→ Creating virtual environment..."
if [ -d "venv" ]; then
    echo "venv already exists"
else
    python3 -m venv venv
    echo "Created venv"
fi

# Install Python packages
echo ""
echo "→ Installing Python dependencies..."
source venv/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "Python packages installed"

# Setup frontend
echo ""
if [ -d "frontend" ]; then
    echo "Installing frontend dependencies..."
    cd frontend
    if [ -f "package.json" ]; then
        npm install
        echo "Frontend packages installed"
    fi
    cd ..
fi

# Check for .env file with API keys
echo ""
echo "Checking environment configuration..."
if [ -f "website_schema_extractor/.env" ]; then
    echo ".env file found"
else
    if [ -f "website_schema_extractor/.env.example" ]; then
        cp website_schema_extractor/.env.example website_schema_extractor/.env
        echo "Created .env from template"
        echo ""
        echo "=========================================="
        echo "IMPORTANT: Configure your API keys!"
        echo "=========================================="
        echo "Edit website_schema_extractor/.env and add:"
        echo "  - OPENAI_API_KEY or"
        echo "  - GOOGLE_API_KEY"
    else
        echo "No .env.example found"
    fi
fi

echo ""
echo "=========================================="
echo "Setup complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Configure API keys in website_schema_extractor/.env"
echo "  2. Start the API:      make run-api"
echo "  3. Start the frontend: make run-frontend"
echo ""
