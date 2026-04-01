@echo off
echo Starting Smart Vision Attendance System...
echo.

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Start the Flask backend
python start_backend.py

REM Keep window open
pause
