@echo off
echo Building ORR Scheduler executable...
call .venv\Scripts\activate.bat
pyinstaller build.spec
echo.
echo Build complete! Check dist\ORR_Scheduler.exe
pause
