@echo off
REM Build script for Windows

echo Building Japanese OCR Tool for Windows...

REM Clean previous builds
echo Cleaning previous builds...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build

REM Install dependencies
echo Installing dependencies...
pip install -e .

REM Build GUI app
echo Building GUI application...
pyinstaller japanese-ocr-gui.spec

REM Build CLI app
echo Building CLI application...
pyinstaller japanese-ocr-cli.spec

echo Build complete!
echo Applications are in the dist\ directory:
dir dist\

echo.
echo To create an installer:
echo 1. Install NSIS (Nullsoft Scriptable Install System)
echo 2. Create an NSIS script to package the executable
echo 3. Or use other tools like Inno Setup