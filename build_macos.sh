#!/bin/bash
# Build script for macOS

echo "Building Japanese OCR Tool for macOS..."

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf dist/ build/

# Install dependencies
echo "Installing dependencies..."
pip3 install -e .

# Build GUI app
echo "Building GUI application..."
pyinstaller japanese-ocr-gui.spec

# Build CLI app
echo "Building CLI application..."
pyinstaller japanese-ocr-cli.spec

echo "Build complete!"
echo "Applications are in the dist/ directory:"
ls -la dist/

echo ""
echo "To create a DMG installer:"
echo "1. Install create-dmg: brew install create-dmg"
echo "2. Run: create-dmg --volname 'Japanese OCR Tool' --window-pos 200 120 --window-size 600 300 --icon-size 100 --icon 'Japanese OCR Tool.app' 175 120 --hide-extension 'Japanese OCR Tool.app' --app-drop-link 425 120 'Japanese-OCR-Tool.dmg' dist/"