"""Settings panel component for Japanese OCR Tool using PyQt6."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QRadioButton, 
    QCheckBox, QComboBox, QGroupBox, QButtonGroup
)
from PyQt6.QtCore import Qt, pyqtSignal
from typing import Dict, Any, Optional
from .page_range_validator import PageRangeValidator


class SettingsPanel(QWidget):
    """OCR settings panel."""
    
    # Signal emitted when settings change
    settings_changed = pyqtSignal()
    
    def __init__(self, parent: Optional[QWidget] = None):
        """
        Initialize settings panel.
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self._create_widgets()
        self._connect_signals()
        
    def _create_widgets(self):
        """Create settings widgets."""
        layout = QVBoxLayout(self)
        
        # 3-column horizontal layout for main settings
        main_settings_layout = QHBoxLayout()
        
        # Column 1: Text orientation
        orient_group = QGroupBox("テキストの向き")
        orient_layout = QVBoxLayout(orient_group)
        
        self.horizontal_radio = QRadioButton("横書き")
        self.vertical_radio = QRadioButton("縦書き")
        self.vertical_radio.setChecked(True)
        
        orient_layout.addWidget(self.horizontal_radio)
        orient_layout.addWidget(self.vertical_radio)
        
        main_settings_layout.addWidget(orient_group)
        
        # Column 2: Output format
        format_group = QGroupBox("出力形式")
        format_layout = QVBoxLayout(format_group)
        
        self.txt_check = QCheckBox("テキスト (.txt)")
        self.md_check = QCheckBox("Markdown (.md)")
        self.md_check.setChecked(True)  # Default to markdown
        
        format_layout.addWidget(self.txt_check)
        format_layout.addWidget(self.md_check)
        
        main_settings_layout.addWidget(format_group)
        
        # Column 3: Language
        lang_group = QGroupBox("言語")
        lang_layout = QVBoxLayout(lang_group)
        
        lang_layout.addWidget(QLabel("OCR言語:"))
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["ja (日本語)", "en (英語)", "ja+en (日本語+英語)"])
        self.lang_combo.setCurrentText("ja (日本語)")
        
        lang_layout.addWidget(self.lang_combo)
        
        main_settings_layout.addWidget(lang_group)
        
        layout.addLayout(main_settings_layout)
        
        # Page range validator
        self.page_validator = PageRangeValidator()
        layout.addWidget(self.page_validator)
        
        # Test mode
        self.test_check = QCheckBox("テストモード（最初の3ページのみ処理）")
        layout.addWidget(self.test_check)
        
        # Test mode info
        self.test_info = QLabel("※テストモードではページ範囲の設定は無視されます")
        self.test_info.setStyleSheet("color: gray; font-style: italic;")
        self.test_info.hide()  # Initially hidden
        layout.addWidget(self.test_info)
        
    def _connect_signals(self):
        """Connect widget signals."""
        self.horizontal_radio.toggled.connect(self.settings_changed.emit)
        self.vertical_radio.toggled.connect(self.settings_changed.emit)
        self.txt_check.toggled.connect(self._on_format_changed)
        self.md_check.toggled.connect(self._on_format_changed)
        self.lang_combo.currentTextChanged.connect(self.settings_changed.emit)
        self.test_check.toggled.connect(self._on_test_mode_changed)
        
    def _on_format_changed(self):
        """Handle output format changes."""
        # Ensure at least one format is selected
        if not self.txt_check.isChecked() and not self.md_check.isChecked():
            # Force markdown if nothing selected
            self.md_check.setChecked(True)
            
        self.settings_changed.emit()
        
    def _on_test_mode_changed(self):
        """Handle test mode toggle."""
        if self.test_check.isChecked():
            # Show info and hide page range
            self.test_info.show()
            self.page_validator.hide()
        else:
            # Hide info and show page range
            self.test_info.hide()
            self.page_validator.show()
            
        self.settings_changed.emit()
        
    def get_settings(self) -> Dict[str, Any]:
        """
        Get current settings.
        
        Returns:
            Dictionary of settings
        """
        # Get orientation
        orientation = "horizontal" if self.horizontal_radio.isChecked() else "vertical"
        
        # Get output format
        output_format = "both"
        if self.txt_check.isChecked() and not self.md_check.isChecked():
            output_format = "txt"
        elif self.md_check.isChecked() and not self.txt_check.isChecked():
            output_format = "md"
            
        # Get language (extract code from display text)
        lang_text = self.lang_combo.currentText()
        if lang_text.startswith("ja ("):
            language = "ja"
        elif lang_text.startswith("en ("):
            language = "en"
        elif lang_text.startswith("ja+en"):
            language = "ja+en"
        else:
            language = "ja"  # fallback
            
        # Get page specification
        test_mode = self.test_check.isChecked()
        if test_mode:
            valid, page_spec, error = True, None, ""
        else:
            valid, page_spec, error = self.page_validator.get_page_spec()
            
        settings = {
            "orientation": orientation,
            "output_format": output_format,
            "language": language,
            "test_mode": test_mode,
            "pages": page_spec if not test_mode else None,
            "page_valid": valid,
            "page_error": error
        }
        
        return settings
        
    def set_total_pages(self, total: int):
        """
        Set total pages for validation.
        
        Args:
            total: Total number of pages
        """
        self.page_validator.set_total_pages(total)
        
    def reset(self):
        """Reset settings to defaults."""
        self.vertical_radio.setChecked(True)
        self.txt_check.setChecked(False)
        self.md_check.setChecked(True)
        self.lang_combo.setCurrentText("ja (日本語)")
        self.test_check.setChecked(False)
        self.page_validator.reset()
        self._on_test_mode_changed()
        
    def is_valid(self) -> bool:
        """
        Check if current settings are valid.
        
        Returns:
            True if settings are valid
        """
        settings = self.get_settings()
        return settings["page_valid"]
        
    def get_validation_error(self) -> str:
        """
        Get validation error message.
        
        Returns:
            Error message or empty string if valid
        """
        settings = self.get_settings()
        return settings["page_error"]