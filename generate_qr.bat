@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"

echo QR Code Generator
echo.
set /p QR_URL=Enter URL and press Enter: 

if "%QR_URL%"=="" (
  echo.
  echo URL is empty. Please run this file again.
  pause
  exit /b 1
)

python generate_qr.py "%QR_URL%"

echo.
if errorlevel 1 (
  echo Failed to generate QR Code.
) else (
  echo QR Code generated successfully.
)

pause
