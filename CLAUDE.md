# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Japanese OCR (Optical Character Recognition) tool built with Python 3.13. The project is in early development stages with minimal implementation.

## Key Commands

### Running the Application
```bash
python main.py
```

### Development Setup
```bash
python -m pip install -e .
```

### Python Version
- Python 3.13 is required (see `.python-version`)
- No virtual environment or package manager currently configured

## Project Structure

- `main.py` - Main application entry point
- `pdf/` - Sample PDF files and OCR output examples
  - Contains `yoko.pdf`, `tate.pdf` (sample documents)
  - `tate_ocr_v.md` - Example OCR output format
- `pyproject.toml` - Python project configuration (minimal setup)

## Development Notes

- No linting, formatting, or testing tools are currently configured
- Dependencies list is empty in pyproject.toml
- When adding OCR functionality, consider libraries like `pytesseract`, `opencv-python`, or `easyocr`
- The project appears to handle both horizontal (yoko) and vertical (tate) Japanese text layouts

## Architecture Considerations

Based on the sample files, the tool likely needs to:
1. Process PDF files containing Japanese text
2. Handle both horizontal and vertical text layouts
3. Output OCR results in markdown format
4. Support different OCR engines for Japanese text recognition
5. 思考・回答は日本語で行うこと。
