@echo off
echo Starting Smart Vision Attendance Backend...
echo Press Ctrl+C to stop the server
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python app.py
echo Server stopped.
pause