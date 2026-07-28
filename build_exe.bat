@echo off
REM Builds a standalone HollowDepths.exe using PyInstaller.
REM Double-click this file, or run it from a terminal in this folder.
REM
REM If you installed Python as e.g. "py -3.12", change PYTHON below to match.

set PYTHON=py -3.12

echo Installing PyInstaller (skips if already installed)...
%PYTHON% -m pip install pyinstaller --quiet
if errorlevel 1 (
    echo.
    echo Failed to install PyInstaller. Make sure PYTHON above matches
    echo the same Python you used to install pygame.
    pause
    exit /b 1
)

echo.
echo Building HollowDepths.exe (this can take a minute)...
%PYTHON% -m PyInstaller --onefile --windowed --name HollowDepths main.py

if errorlevel 1 (
    echo.
    echo Build failed. Scroll up for the error.
    pause
    exit /b 1
)

echo.
echo Done! Your executable is at: dist\HollowDepths.exe
echo You can copy just that one file anywhere and run it standalone.
pause
