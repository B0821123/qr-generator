@echo off
setlocal
chcp 65001 >nul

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
  echo Please install official 64-bit Python first:
  echo https://www.python.org/downloads/windows/
  echo.
  pause
  exit /b 1
)

echo Python:
%PYTHON_EXE% -c "import sys, platform, tkinter; print(sys.executable); print(platform.architecture()[0]); print('tkinter: OK')"
echo.
echo Installing PyInstaller...
%PYTHON_EXE% -m pip install pyinstaller

echo.
if errorlevel 1 (
  echo Installation failed.
) else (
  echo PyInstaller installed successfully.
)

pause
