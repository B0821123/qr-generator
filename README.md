# QR Code Generator

Reusable QR Code generator for portfolio links and other URLs.

## BAT Usage

1. Double-click `generate_qr.bat`.
2. Paste a URL.
3. Press Enter.
4. Check the generated files in the `output` folder.

The tool creates both PNG and SVG files.
The newest files are also copied to `output/latest-qr.png` and `output/latest-qr.svg`.

## Command Line

```powershell
cd C:\Users\a0919\OneDrive\桌面\GitHub_Projects\qr-generator
python generate_qr.py "https://b0821123.github.io/DarrenTai-Portfolio/"
```

## Windows App

`qr_app.py` is a small desktop app with a URL input box and an output folder selector.

To package it as a Windows exe:

1. Install 64-bit Python from https://www.python.org/.
2. Install PyInstaller:

```powershell
python -m pip install pyinstaller
```

3. Double-click `build_windows_app.bat`.
4. The generated app will be:

```text
dist\QRCodeGenerator.exe
```

If your Python does not include Tkinter, build the console app instead:

```text
build_console_app.bat
dist\QRCodeGeneratorConsole.exe
```

The console app opens a command window, asks for a URL, then generates PNG and SVG files.

## Note

The generator includes a local QR encoding library in the `vendor` folder, so it can run without installing extra Python packages.
