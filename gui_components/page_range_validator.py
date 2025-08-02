"""Page range validation component for Japanese OCR Tool using PyQt6."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QRadioButton,
    QLineEdit, QGroupBox, QSpinBox, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QIntValidator
from typing import Optional, Tuple


class PageRangeValidator(QWidget):
    """Page range validation widget."""

    # Signal emitted when validation state changes
    validation_changed = pyqtSignal(bool, str)  # (is_valid, error_message)

    def __init__(self, parent: Optional[QWidget] = None):
        """
        Initialize page range validator.

        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.total_pages: Optional[int] = None
        self._create_widgets()
        self._connect_signals()

    def _create_widgets(self):
        """Create validator widgets."""
        layout = QVBoxLayout(self)

        # Group box for page range
        group_box = QGroupBox("ページ範囲")
        group_layout = QVBoxLayout(group_box)

        # Compact horizontal layout for all options
        options_layout = QHBoxLayout()

        # All pages option
        self.all_pages_radio = QRadioButton("全ページ")
        self.all_pages_radio.setChecked(True)
        options_layout.addWidget(self.all_pages_radio)

        # Range option
        self.range_radio = QRadioButton("範囲指定:")
        options_layout.addWidget(self.range_radio)

        self.start_spin = QSpinBox()
        self.start_spin.setMinimum(1)
        self.start_spin.setMaximum(2000)
        self.start_spin.setValue(1)
        self.start_spin.setEnabled(False)
        self.start_spin.setFixedWidth(60)
        options_layout.addWidget(self.start_spin)

        options_layout.addWidget(QLabel("終了"))

        self.end_spin = QSpinBox()
        self.end_spin.setMinimum(1)
        self.end_spin.setMaximum(2000)
        self.end_spin.setValue(1)
        self.end_spin.setEnabled(False)
        self.end_spin.setFixedWidth(60)
        options_layout.addWidget(self.end_spin)

        # Specific pages option
        self.specific_radio = QRadioButton("特定ページ:")
        options_layout.addWidget(self.specific_radio)

        self.specific_edit = QLineEdit()
        self.specific_edit.setPlaceholderText("例: 1,3,5,10")
        self.specific_edit.setEnabled(False)
        self.specific_edit.setFixedWidth(80)
        options_layout.addWidget(self.specific_edit)

        options_layout.addStretch()
        group_layout.addLayout(options_layout)

        layout.addWidget(group_box)

        # Error message label
        self.error_label = QLabel()
        self.error_label.setStyleSheet("color: red; font-weight: bold;")
        self.error_label.setWordWrap(True)
        layout.addWidget(self.error_label)

    def _connect_signals(self):
        """Connect widget signals."""
        self.all_pages_radio.toggled.connect(self._on_radio_changed)
        self.range_radio.toggled.connect(self._on_radio_changed)
        self.specific_radio.toggled.connect(self._on_radio_changed)

        self.start_spin.valueChanged.connect(self._validate)
        self.end_spin.valueChanged.connect(self._validate)
        self.specific_edit.textChanged.connect(self._validate)

    def _on_radio_changed(self):
        """Handle radio button state changes."""
        # Enable/disable controls based on selection
        self.start_spin.setEnabled(self.range_radio.isChecked())
        self.end_spin.setEnabled(self.range_radio.isChecked())
        self.specific_edit.setEnabled(self.specific_radio.isChecked())

        # Clear error and validate
        self.error_label.clear()
        self._validate()

    def _validate(self):
        """Validate current input."""
        if self.all_pages_radio.isChecked():
            self._set_valid()
            return

        if self.range_radio.isChecked():
            self._validate_range()
        elif self.specific_radio.isChecked():
            self._validate_specific()

    def _validate_range(self):
        """Validate range input."""
        start = self.start_spin.value()
        end = self.end_spin.value()

        if start > end:
            self._set_error(f"開始ページ({start})は終了ページ({end})以下にしてください")
            return

        if self.total_pages and end > self.total_pages:
            self._set_error(f"PDFは{self.total_pages}ページまでです")
            return

        self._set_valid()

    def _validate_specific(self):
        """Validate specific pages input."""
        text = self.specific_edit.text().strip()

        if not text:
            self._set_error("ページ番号を入力してください")
            return

        try:
            # Parse comma-separated pages
            pages = []
            for part in text.split(','):
                part = part.strip()
                if not part:
                    continue

                page_num = int(part)
                if page_num <= 0:
                    self._set_error(f"ページ番号は1以上の整数を入力してください: {page_num}")
                    return

                if page_num > 2000:
                    self._set_error(f"ページ番号は2000以下を指定してください: {page_num}")
                    return

                if self.total_pages and page_num > self.total_pages:
                    self._set_error(f"PDFは{self.total_pages}ページまでです: {page_num}")
                    return

                pages.append(page_num)

            if not pages:
                self._set_error("有効なページ番号が入力されていません")
                return

            # Check for duplicates
            if len(pages) != len(set(pages)):
                self._set_error("重複したページ番号があります")
                return

            self._set_valid()

        except ValueError:
            self._set_error("ページ番号は整数で入力してください（カンマ区切り）")

    def _set_valid(self):
        """Set validation state to valid."""
        self.error_label.clear()
        self.validation_changed.emit(True, "")

    def _set_error(self, message: str):
        """
        Set validation state to error.

        Args:
            message: Error message
        """
        self.error_label.setText(message)
        self.validation_changed.emit(False, message)

    def set_total_pages(self, total: int):
        """
        Set total pages for validation.

        Args:
            total: Total number of pages
        """
        self.total_pages = total

        # Update spinbox maximums
        if total <= 2000:
            self.start_spin.setMaximum(total)
            self.end_spin.setMaximum(total)
        else:
            self.start_spin.setMaximum(2000)
            self.end_spin.setMaximum(2000)

        # Re-validate
        self._validate()

    def get_page_spec(self) -> Tuple[bool, Optional[str], str]:
        """
        Get validated page specification.

        Returns:
            Tuple of (is_valid, page_spec, error_message)
        """
        if self.all_pages_radio.isChecked():
            return True, None, ""

        if self.range_radio.isChecked():
            start = self.start_spin.value()
            end = self.end_spin.value()

            if start > end:
                error = f"開始ページ({start})は終了ページ({end})以下にしてください"
                return False, None, error

            if self.total_pages and end > self.total_pages:
                error = f"PDFは{self.total_pages}ページまでです"
                return False, None, error

            return True, f"{start}-{end}", ""

        if self.specific_radio.isChecked():
            text = self.specific_edit.text().strip()

            if not text:
                return False, None, "ページ番号を入力してください"

            try:
                pages = []
                for part in text.split(','):
                    part = part.strip()
                    if part:
                        page_num = int(part)
                        if page_num <= 0:
                            error = f"ページ番号は1以上の整数を入力してください: {page_num}"
                            return False, None, error
                        if page_num > 2000:
                            error = f"ページ番号は2000以下を指定してください: {page_num}"
                            return False, None, error
                        if self.total_pages and page_num > self.total_pages:
                            error = f"PDFは{self.total_pages}ページまでです: {page_num}"
                            return False, None, error
                        pages.append(page_num)

                if not pages:
                    return False, None, "有効なページ番号が入力されていません"

                if len(pages) != len(set(pages)):
                    return False, None, "重複したページ番号があります"

                return True, text, ""

            except ValueError:
                return False, None, "ページ番号は整数で入力してください（カンマ区切り）"

        return False, None, "ページ範囲が選択されていません"

    def reset(self):
        """Reset to default state."""
        self.all_pages_radio.setChecked(True)
        self.start_spin.setValue(1)
        self.end_spin.setValue(1)
        self.specific_edit.clear()
        self.error_label.clear()
        self.total_pages = None
