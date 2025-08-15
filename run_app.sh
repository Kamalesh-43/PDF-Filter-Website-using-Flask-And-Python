#!/bin/bash
# Simple startup script for PDF Keyword Extractor

echo "==================================="
echo "PDF Keyword Extractor"
echo "==================================="
echo ""

# Check if we're in the right directory
if [ ! -f "app.py" ]; then
    echo "Error: app.py not found. Please run this script from the project directory."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Error: Virtual environment not found. Creating one..."
    python -m venv .venv
fi

# Activate virtual environment and run app
echo "Starting Flask application..."
echo "Open your browser and go to: http://127.0.0.1:5000"
echo "Press Ctrl+C to stop the server"
echo ""

.venv/Scripts/python.exe app.py
