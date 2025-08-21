#!/usr/bin/env python3
"""PyQt6 GUI application for Japanese OCR Tool."""

import sys
import os
from pathlib import Path
import threading
from typing import Optional

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QMessageBox, QDialog, QTextEdit, QScrollArea
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QIcon

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
from core import OCRProcessor
from gui_components import FileSelector, SettingsPanel, ResultViewer, SettingsDialog


class OCRWorker(QThread):
    """Background worker for OCR processing."""

    # Signals
    finished = pyqtSignal(dict)  # output_files
    error = pyqtSignal(str)  # error_message
    progress = pyqtSignal(str)  # status_message

    def __init__(self, processor: OCRProcessor, file_path: Path, settings: dict):
        """
        Initialize worker.

        Args:
            processor: OCR processor instance
            file_path: PDF file path
            settings: Processing settings
        """
        super().__init__()
        self.processor = processor
        self.file_path = file_path
        self.settings = settings

    def run(self):
        """Run OCR processing in background."""
        try:
            self.progress.emit(f"{self.file_path.name} を処理中...")

            # Process PDF with progress callback
            output_files = self.processor.process_pdf(
                pdf_path=str(self.file_path),
                output_format=self.settings["output_format"],
                language=self.settings["language"],
                orientation=self.settings["orientation"],
                pages=self.settings["pages"],
                test_mode=self.settings["test_mode"],
                progress_callback=self.progress.emit
            )

            self.finished.emit(output_files)

        except Exception as e:
            self.error.emit(str(e))


class EnvironmentDialog(QDialog):
    """Dialog for environment setup instructions."""

    def __init__(self, parent: Optional[QWidget], errors: list):
        """
        Initialize environment dialog.

        Args:
            parent: Parent widget
            errors: List of error messages
        """
        super().__init__(parent)
        self.setWindowTitle("環境設定")
        self.setModal(True)
        self.resize(600, 500)

        layout = QVBoxLayout(self)

        # Error message
        error_label = QLabel("以下のエラーが発生しました:")
        error_label.setStyleSheet("font-weight: bold; color: red;")
        layout.addWidget(error_label)

        for error in errors:
            err_label = QLabel(f"• {error}")
            err_label.setStyleSheet("color: red; margin-left: 20px;")
            layout.addWidget(err_label)

        # Instructions
        inst_label = QLabel("設定方法:")
        inst_label.setStyleSheet("font-weight: bold; margin-top: 20px;")
        layout.addWidget(inst_label)

        instructions = QTextEdit()
        instructions.setReadOnly(True)
        instructions.setPlainText("""1. プロジェクトルートに .env ファイルを作成

2. 以下の内容を設定:
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json
GCS_BUCKET_NAME=your-bucket-name

3. Google Cloud Consoleで:
   - Cloud Vision APIを有効化
   - サービスアカウントを作成
   - Storage Object Admin権限を付与
   - 認証キー(JSON)をダウンロード

4. アプリケーションを再起動""")
        layout.addWidget(instructions)

        # Close button
        close_btn = QPushButton("閉じる")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)


class OCRMainWindow(QMainWindow):
    """Main OCR application window."""

    def __init__(self):
        """Initialize main window."""
        super().__init__()
        self.processor: Optional[OCRProcessor] = None
        self.worker: Optional[OCRWorker] = None

        # Initialize config manager
        from core.config_manager import ConfigManager
        self.config_manager = ConfigManager()

        # Load environment variables from config
        self._load_config_to_env()

        self._init_ui()
        self._check_environment()

    def _load_config_to_env(self):
        """Load configuration to environment variables."""
        api_key = self.config_manager.get_api_key()
        bucket = self.config_manager.get_gcs_bucket()
        
        if api_key:
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = api_key
        if bucket:
            os.environ["GCS_BUCKET_NAME"] = bucket

    def _init_ui(self):
        """Initialize user interface."""
        self.setWindowTitle("日本語OCRツール")
        self.setGeometry(100, 100, 850, 1200)
        self.setMinimumSize(750, 550)

        # Scroll area for better resizing
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setCentralWidget(scroll_area)

        # Central widget inside scroll area
        central_widget = QWidget()
        scroll_area.setWidget(central_widget)

        # Main layout
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(15)  # 間隔を少し縮める
        layout.setContentsMargins(15, 15, 15, 15)  # マージンを少し縮める

        # Title and settings button row
        title_layout = QHBoxLayout()

        title = QLabel("日本語OCRツール")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        title_layout.addWidget(title)

        title_layout.addStretch()

        # Settings button
        self.settings_btn = QPushButton("⚙️ 設定")
        self.settings_btn.clicked.connect(self._show_settings)
        self.settings_btn.setStyleSheet("""
            QPushButton {
                padding: 6px 12px;
                font-size: 12px;
                font-weight: bold;
                color: #333333;
                border: 1px solid #999999;
                border-radius: 4px;
                background-color: #ffffff;
            }
            QPushButton:hover {
                background-color: #f0f0f0;
                border-color: #666666;
            }
        """)
        title_layout.addWidget(self.settings_btn)

        layout.addLayout(title_layout)

        # File selector
        self.file_selector = FileSelector()
        self.file_selector.file_selected.connect(self._on_file_selected)
        layout.addWidget(self.file_selector)

        # Settings panel
        self.settings_panel = SettingsPanel()
        self.settings_panel.settings_changed.connect(self._on_settings_changed)
        layout.addWidget(self.settings_panel)

        # Process button
        self.process_btn = QPushButton("OCR処理を開始")
        self.process_btn.setEnabled(False)
        self.process_btn.clicked.connect(self._start_processing)

        # Style the process button
        self.process_btn.setStyleSheet("""
            QPushButton {
                font-size: 14px;
                font-weight: bold;
                padding: 10px 20px;
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
        """)
        layout.addWidget(self.process_btn)

        # Result viewer
        self.result_viewer = ResultViewer()
        self.result_viewer.clear_requested.connect(self._on_clear_requested)
        layout.addWidget(self.result_viewer)

    def _check_environment(self):
        """Check environment configuration."""
        # Check if credentials are configured using config manager
        if not self.config_manager.has_credentials():
            # Show API settings dialog instead of error dialog
            self._show_settings()
        else:
            # Initialize processor
            try:
                api_key = self.config_manager.get_api_key()
                bucket = self.config_manager.get_gcs_bucket()
                
                # Set environment variables for current session
                if api_key:
                    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = api_key
                if bucket:
                    os.environ["GCS_BUCKET_NAME"] = bucket
                
                self.processor = OCRProcessor(bucket)
            except Exception as e:
                QMessageBox.critical(
                    self,
                    "初期化エラー",
                    f"OCRプロセッサーの初期化に失敗しました:\n{e}\n\nAPI設定を確認してください。"
                )
                self._show_settings()

    def _show_environment_dialog(self, errors: list):
        """
        Show environment setup dialog (deprecated - use _show_settings instead).

        Args:
            errors: List of error messages
        """
        # Redirect to API settings dialog
        self._show_settings()

    def _on_file_selected(self, file_path: Path):
        """
        Handle file selection.

        Args:
            file_path: Selected PDF file path
        """
        # Enable process button if we have a processor
        if self.processor:
            self.process_btn.setEnabled(True)

        # TODO: Get page count and set to settings panel
        # This would require PyMuPDF or similar
        # self.settings_panel.set_total_pages(page_count)

    def _on_settings_changed(self):
        """Handle settings change."""
        # Could validate settings here if needed
        pass

    def _on_clear_requested(self):
        """Handle clear request from result viewer."""
        # Reset file selector and process button
        self.file_selector.clear()
        self.process_btn.setEnabled(False)

    def _show_settings(self):
        """Show settings dialog."""
        dialog = SettingsDialog(self)
        dialog.settings_saved.connect(self._on_settings_saved)
        dialog.exec()

    def _on_settings_saved(self):
        """Handle settings saved - reinitialize processor."""
        # Reload configuration from config manager
        self._load_config_to_env()

        # Re-check environment and reinitialize processor
        try:
            bucket = self.config_manager.get_gcs_bucket()
            if bucket:
                self.processor = OCRProcessor(bucket)
                QMessageBox.information(
                    self,
                    "設定完了",
                    "API設定が正常に保存され、OCRプロセッサーが初期化されました。"
                )
        except Exception as e:
            QMessageBox.critical(
                self,
                "初期化エラー",
                f"OCRプロセッサーの初期化に失敗しました:\n{e}"
            )

    def _start_processing(self):
        """Start OCR processing."""
        if not self.processor:
            QMessageBox.warning(
                self,
                "警告",
                "OCRプロセッサーが初期化されていません"
            )
            return

        # Get selected file
        file_path = self.file_selector.get_selected_file()
        if not file_path:
            QMessageBox.warning(self, "警告", "PDFファイルを選択してください")
            return

        # Get settings
        settings = self.settings_panel.get_settings()

        # Validate settings
        if not settings["page_valid"]:
            QMessageBox.critical(self, "エラー", settings["page_error"])
            return

        # Disable UI during processing
        self.process_btn.setEnabled(False)
        self.process_btn.setText("処理中...")

        # Start processing
        self.result_viewer.set_processing(f"{file_path.name} を処理中...")

        # Create and start worker thread
        self.worker = OCRWorker(self.processor, file_path, settings)
        self.worker.finished.connect(self._on_processing_finished)
        self.worker.error.connect(self._on_processing_error)
        self.worker.progress.connect(self._on_processing_progress)
        self.worker.start()

    def _on_processing_progress(self, message: str):
        """
        Handle processing progress.

        Args:
            message: Progress message
        """
        self.result_viewer.set_processing(message)

    def _on_processing_finished(self, output_files: dict):
        """
        Handle processing completion.

        Args:
            output_files: Dictionary of output files
        """
        # Re-enable UI
        self.process_btn.setEnabled(True)
        self.process_btn.setText("OCR処理を開始")

        # Convert to Path objects
        output_paths = {
            fmt: Path(path) for fmt, path in output_files.items()
        }

        self.result_viewer.set_completed(output_paths)

        # Clean up worker
        self.worker = None

    def _on_processing_error(self, error: str):
        """
        Handle processing error.

        Args:
            error: Error message
        """
        # Re-enable UI
        self.process_btn.setEnabled(True)
        self.process_btn.setText("OCR処理を開始")

        self.result_viewer.set_error(error)

        # Clean up worker
        self.worker = None

    def closeEvent(self, event):
        """Handle window close event."""
        # Clean up worker thread if running
        if self.worker and self.worker.isRunning():
            reply = QMessageBox.question(
                self,
                "確認",
                "処理中です。本当に終了しますか？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.worker.terminate()
                self.worker.wait()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()


def main():
    """Main entry point for PyQt6 GUI."""
    app = QApplication(sys.argv)

    # Set application properties
    app.setApplicationName("日本語OCRツール")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Japanese OCR Tool")

    # Create and show main window
    window = OCRMainWindow()
    window.show()

    # Run application
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
