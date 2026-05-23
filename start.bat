@echo off
chcp 65001 >nul
echo ====================================
echo   Xingzhewujiang Website Server
echo ====================================
echo.
echo Checking Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3 first.
    pause
    exit /b
)
echo Python is ready.
echo.
echo Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    pip3 install -r requirements.txt
)
echo Dependencies installed.
echo.
echo Starting server...
echo.
echo   Website: http://localhost:5000
echo   Admin:   http://localhost:5000/admin
echo   Account: admin / admin123
echo.
echo Press Ctrl+C to stop
echo ====================================
python app.py
pause
