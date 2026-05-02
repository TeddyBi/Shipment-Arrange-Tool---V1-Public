@echo off
REM Quick run script for ORR Scheduler Function 1.1
REM Usage: Double-click this file or run from command prompt

echo ============================================
echo ORR Scheduler - Function 1.1
echo Weekly Demand Processing
echo ============================================
echo.

REM Check if virtual environment exists
if not exist ".venv\Scripts\activate.ps1" (
    echo ERROR: Virtual environment not found!
    echo Please run setup first.
    pause
    exit /b 1
)

REM Activate virtual environment and run
echo Activating environment...
call .venv\Scripts\activate.bat

echo.
echo Running Function 1.1...
echo.

python run_demo.py

echo.
echo ============================================
echo Processing complete!
echo Check output folder for results.
echo ============================================
pause
