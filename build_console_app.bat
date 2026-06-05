@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"

echo Building QR Code Generator Console App for Windows 64-bit
echo.

set "PYTHON_EXE=%USERPROFILE%\.platformio\penv\Scripts\python.exe"
if not exist "%PYTHON_EXE%" (
  set "PYTHON_EXE=python"
)

"%PYTHON_EXE%" -c "import sys, platform; print('Python:', sys.executable); print('Python architecture:', platform.architecture()[0])"
"%PYTHON_EXE%" -c "import PyInstaller" >nul 2>nul
if errorlevel 1 (
  echo.
  echo PyInstaller is not installed in this Python environment:
  echo %PYTHON_EXE%
  echo Install it first with:
  echo "%PYTHON_EXE%" -m pip install pyinstaller
  echo.
  pause
  exit /b 1
)

"%PYTHON_EXE%" -m PyInstaller ^
  --noconfirm ^
  --clean ^
  --onefile ^
  --console ^
  --name QRCodeGeneratorConsole ^
  --paths vendor ^
  --hidden-import qrcodegen ^
  generate_qr.py

echo.
if errorlevel 1 (
  echo Build failed.
) else (
  echo Build completed.
  echo EXE path:
  echo %CD%\dist\QRCodeGeneratorConsole.exe
)

pause
