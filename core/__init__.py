"""Core functionality for Japanese OCR Tool."""

from .ocr_processor import OCRProcessor
from .gcs_handler import GCSHandler

__all__ = ['OCRProcessor', 'GCSHandler']