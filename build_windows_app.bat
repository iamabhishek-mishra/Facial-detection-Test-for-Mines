@echo off
echo ====================================================================
echo Building Windows Application - Sleepiness Monitor
echo ====================================================================
echo.

echo Installing PyInstaller...
pip install pyinstaller
echo.

echo Building executable...
pyinstaller --onefile --windowed --name="SleepinessMonitor" --icon=NONE ^
    --add-data="enhanced_detector.py;." ^
    --add-data="object_detector.py;." ^
    --hidden-import=cv2 ^
    --hidden-import=PIL ^
    --hidden-import=numpy ^
    windows_app.py

if errorlevel 1 (
    echo.
    echo ERROR: Build failed!
    pause
    exit /b 1
)

echo.
echo ====================================================================
echo Build Complete!
echo ====================================================================
echo.
echo Executable location: dist\SleepinessMonitor.exe
echo.
echo You can now:
echo 1. Run dist\SleepinessMonitor.exe
echo 2. Copy it to any Windows computer
echo 3. No Python installation needed on target computer
echo.
pause
