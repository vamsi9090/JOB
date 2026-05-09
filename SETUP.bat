@echo off
echo ==========================================
echo VAMSHI'S JOB AGENT - SETUP
echo ==========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH.
    echo.
    echo Please install Python 3.8+ from https://python.org
    echo IMPORTANT: Check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

echo ✅ Python found
echo.

REM Install dependencies
echo 📦 Installing required packages...
echo This may take a few minutes...
echo.

python -m pip install --upgrade pip -q
python -m pip install requests beautifulsoup4 pandas python-docx openpyxl lxml -q

if errorlevel 1 (
    echo ❌ Failed to install packages. Please check your internet connection.
    pause
    exit /b 1
)

echo.
echo ✅ All dependencies installed successfully!
echo.
echo ==========================================
echo NEXT STEPS:
echo ==========================================
echo 1. Place your resume in: resumes\standard_resume.txt
 echo 2. Customize settings in: config.py (optional)
echo 3. Double-click RUN_AGENT.bat to start!
echo.
pause
