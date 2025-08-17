#!/bin/bash

echo "🚀 Setting up Local Intent Detection Agent..."

# Check if Python 3.8+ is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Python $PYTHON_VERSION is installed, but Python $REQUIRED_VERSION or higher is required."
    exit 1
fi

echo "✅ Python $PYTHON_VERSION detected"

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama is not installed."
    echo "Installing Ollama..."
    curl -fsSL https://ollama.ai/install.sh | sh
fi

echo "✅ Ollama is installed"

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags &> /dev/null; then
    echo "🔄 Starting Ollama service..."
    ollama serve &
    sleep 5
fi

echo "✅ Ollama service is running"

# Pull Phi-3 model if not already present
echo "🔄 Checking for Phi-3 model..."
if ! ollama list | grep -q "phi3:mini"; then
    echo "📥 Pulling Phi-3 mini model (this may take a few minutes)..."
    ollama pull phi3:mini
else
    echo "✅ Phi-3 mini model is already installed"
fi

# Create virtual environment
echo "🔄 Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "🔄 Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "🔄 Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "🔄 Creating directories..."
mkdir -p data
mkdir -p logs

# Copy environment file
if [ ! -f .env ]; then
    echo "🔄 Creating .env file..."
    cp .env.example .env
else
    echo "✅ .env file already exists"
fi

# Install package in development mode
echo "🔄 Installing package..."
pip install -e .

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start using the agent:"
echo "1. Activate the virtual environment: source venv/bin/activate"
echo "2. Run the agent: intent-agent"
echo ""
echo "Or run directly with: python -m src.cli.main"
echo ""