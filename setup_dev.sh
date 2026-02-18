#!/bin/bash
# Development environment setup script for Divano
set -e

echo "Setting up development environment for Divano..."

# Configure git to handle divergent branches
echo "Configuring git settings..."
git config pull.rebase false

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
else
    echo "Virtual environment already exists."
fi

# Activate virtual environment and install dependencies
echo "Installing dependencies..."
if [ -f "requirements.txt" ]; then
    source venv/bin/activate
    pip install -r requirements.txt
else
    echo "Warning: requirements.txt not found. Skipping dependency installation."
fi

# Check for .env file
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        echo "Copying .env.example to .env..."
        cp .env.example .env
        echo "Please edit .env with your configuration."
    else
        echo "Warning: No .env.example file found."
    fi
else
    echo ".env file already exists."
fi

echo "Setup complete! To activate the virtual environment, run:"
echo "  source venv/bin/activate"
echo "Then run the application with:"
echo "  python main.py"
