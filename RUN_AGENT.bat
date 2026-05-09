@echo off
cd /d "%~dp0"
echo ==========================================
echo VAMSHI'S JOB APPLICATION AGENT V3
echo ==========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please run SETUP.bat first.
    pause
    exit /b 1
)

REM Run the agent
python job_agent.py

echo.
echo ==========================================
echo Agent session ended.
echo ==========================================
pause
