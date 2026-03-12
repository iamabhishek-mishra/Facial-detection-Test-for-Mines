@echo off
echo ====================================================================
echo Worker Readiness Monitoring System - Installation Script
echo ====================================================================
echo.

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo Python found!
python --version
echo.

echo Installing required packages...
echo This may take a few minutes...
echo.

pip install --upgrade pip
pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ERROR: Installation failed
    echo.
    echo If dlib installation failed, try:
    echo 1. Install Visual Studio Build Tools
    echo 2. Run: pip install cmake
    echo 3. Run: pip install dlib
    echo.
    pause
    exit /b 1
)

echo.
echo ====================================================================
echo Installation Complete!
echo ====================================================================
echo.

echo Creating logs directory...
if not exist "logs" mkdir logs

echo Creating exports directory...
if not exist "exports" mkdir exports

echo.
echo Running system tests...
echo.
python test_system.py

echo.
echo ====================================================================
echo Ready to use!
echo ====================================================================
echo.
echo To start the system, run:
echo   python quick_start.py
echo.
echo Or choose a specific mode:
echo   python client_standalone.py WORKER_001  (Standalone mode)
echo   python server.py                        (Server mode)
echo   python main.py                          (Basic mode)
echo   python view_analytics.py                (Analytics)
echo.
echo For more information, see:
echo   README.md        - Full documentation
echo   QUICK_START.md   - Quick start guide
echo   DEPLOYMENT.md    - Deployment guide
echo.
pause
