@echo off
cd /d "c:\Users\kamal\Documents\extract pdf"
echo Starting PDF Keyword Extractor...
echo.
echo Files in directory:
dir /b
echo.
echo Starting Flask application...
echo Open your browser and go to: http://127.0.0.1:5000
echo Press Ctrl+C to stop the server
echo.
".venv\Scripts\python.exe" app.py
