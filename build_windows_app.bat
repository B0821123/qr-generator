@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"

echo Building QR Code Generator for Windows 64-bit
echo.

set "PYTHON_EXE="

py -3 -c "import tkinter" >nul 2>nul
if not errorlevel 1 (
  set "PYTHON_EXE=py -3"
)

if "%PYTHON_EXE%"=="" (
  python -c "import tkinter" >nul 2>nul
  if not errorlevel 1 (
    set "PYTHON_EXE=python"
  )
)

if "%PYTHON_EXE%"=="" (
  echo No Python with tkinter was found.
  echo.
  echo Please install official 64-bit Python from:
  echo https://www.python.org/downloads/windows/
  echo.
  echo During installation, choose Customize installation and make sure these are checked:
  echo - pip
  echo - tcl/tk and IDLE
  echo - py launcher
  echo.
  pause
  exit /b 1
)

%PYTHON_EXE% -c "import sys, platform, tkinter; print('Python:', sys.executable); print('Python architecture:', platform.architecture()[0]); print('tkinter: OK')"
%PYTHON_EXE% -c "import PyInstaller" >nul 2>nul
if errorlevel 1 (
  echo.
  echo PyInstaller is not installed in this Python environment:
  echo %PYTHON_EXE%
  echo Install it first with:
  echo %PYTHON_EXE% -m pip install pyinstaller
  echo.
  pause
  exit /b 1
)

%PYTHON_EXE% -m PyInstaller ^
  --noconfirm ^
  --clean ^
  --onefile ^
  --windowed ^
  --name QRCodeGenerator ^
  --paths vendor ^
  --hidden-import qrcodegen ^
  qr_app.py

echo.
if errorlevel 1 (
  echo Build failed.
) else (
  echo Build completed.
  echo EXE path:
  echo %CD%\dist\QRCodeGenerator.exe
)

pause
