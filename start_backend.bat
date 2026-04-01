@echo off
echo ========================================
echo Smart Vision Attendance System
echo Backend Service Starter
echo ========================================
echo.

REM Activate virtual environment
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment.
    echo Please ensure the virtual environment exists at .venv
    pause
    exit /b 1
)

REM Check if required packages are installed
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install required packages.
        pause
        exit /b 1
    )
)

echo Starting Backend Service Manager...
echo This will keep the Flask backend running reliably.
echo The service is running in the background.
echo.

pythonw start_backend.py

echo.
echo Backend service stopped.
pause
