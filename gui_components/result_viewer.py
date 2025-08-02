"""Result viewer component for Japanese OCR Tool using PyQt6."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTextEdit, QGroupBox, QProgressBar, QMessageBox, QSplitter
)
from PyQt6.QtCore import Qt, pyqtSignal, QUrl
from PyQt6.QtGui import QFont, QDesktopServices
from pathlib import Path
from typing import Dict, Optional
import subprocess
import platform


class ResultViewer(QWidget):
    """OCR result viewer and file management."""
    
    # Signal emitted when clear is requested
    clear_requested = pyqtSignal()
    
    def __init__(self, parent: Optional[QWidget] = None):
        """
        Initialize result viewer.
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.output_files: Dict[str, Path] = {}
        self._create_widgets()
        
    def _create_widgets(self):
        """Create result viewer widgets."""
        layout = QVBoxLayout(self)
        
        # Status group
        status_group = QGroupBox("処理状況")
        status_layout = QVBoxLayout(status_group)
        
        # Status label
        self.status_label = QLabel("待機中...")
        status_font = QFont()
        status_font.setPointSize(11)
        status_font.setBold(True)
        self.status_label.setFont(status_font)
        status_layout.addWidget(self.status_label)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        status_layout.addWidget(self.progress_bar)
        
        # Log area section with splitter for resizing
        log_section = QWidget()
        log_section_layout = QVBoxLayout(log_section)
        log_section_layout.setContentsMargins(0, 0, 0, 0)
        
        # Log area label
        log_label = QLabel("処理ログ:")
        log_label.setStyleSheet("font-weight: bold; margin-top: 10px;")
        log_section_layout.addWidget(log_label)
        
        # Log area
        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.setPlaceholderText("処理が開始されるとログが表示されます...")
        self.log_area.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                padding: 8px;
                font-family: 'Courier New', monospace;
                font-size: 10px;
            }
        """)
        log_section_layout.addWidget(self.log_area)
        
        # Create splitter to make log area resizable
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Add status content (without log)
        status_content = QWidget()
        status_content_layout = QVBoxLayout(status_content)
        status_content_layout.setContentsMargins(0, 0, 0, 0)
        status_content_layout.addWidget(self.status_label)
        status_content_layout.addWidget(self.progress_bar)
        
        splitter.addWidget(status_content)
        splitter.addWidget(log_section)
        
        # Set initial sizes - status area smaller, log area larger
        splitter.setSizes([50, 100])
        splitter.setStretchFactor(0, 0)  # Status area doesn't stretch
        splitter.setStretchFactor(1, 1)  # Log area stretches
        
        status_layout.addWidget(splitter)
        layout.addWidget(status_group)
        
        # Output files group
        files_group = QGroupBox("出力ファイル")
        self.files_layout = QVBoxLayout(files_group)
        
        # No files label (initially shown)
        self.no_files_label = QLabel("まだファイルが出力されていません")
        self.no_files_label.setStyleSheet("color: gray; font-style: italic;")
        self.files_layout.addWidget(self.no_files_label)
        
        layout.addWidget(files_group)
        
        # Action buttons
        button_layout = QHBoxLayout()
        
        self.open_folder_btn = QPushButton("フォルダを開く")
        self.open_folder_btn.clicked.connect(self._open_folder)
        self.open_folder_btn.setEnabled(False)
        button_layout.addWidget(self.open_folder_btn)
        
        self.clear_btn = QPushButton("クリア")
        self.clear_btn.clicked.connect(self._clear)
        self.clear_btn.setEnabled(False)
        button_layout.addWidget(self.clear_btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
    def set_processing(self, message: str = "処理中..."):
        """
        Set processing state.
        
        Args:
            message: Status message
        """
        self.status_label.setText(message)
        self.status_label.setStyleSheet("color: #2E7D32; font-weight: bold;")
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        self.clear_btn.setEnabled(False)
        
        # Add message to log area with timestamp
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_area.append(f"[{timestamp}] {message}")
        
        # Auto-scroll to bottom
        cursor = self.log_area.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        self.log_area.setTextCursor(cursor)
        
    def set_completed(self, output_files: Dict[str, Path]):
        """
        Set completed state.
        
        Args:
            output_files: Dictionary of output files {format: path}
        """
        self.status_label.setText("処理完了！")
        self.status_label.setStyleSheet("color: green;")
        self.progress_bar.setVisible(False)
        self.output_files = output_files
            
        # Clear existing file buttons
        self._clear_file_buttons()
        
        # Create file buttons
        if output_files:
            self.no_files_label.hide()
            for format_type, file_path in output_files.items():
                self._create_file_button(format_type, file_path)
        else:
            self.no_files_label.show()
            self.no_files_label.setText("出力ファイルがありません")
            
        # Enable action buttons
        self.open_folder_btn.setEnabled(bool(output_files))
        self.clear_btn.setEnabled(True)
        
    def set_error(self, error_message: str):
        """
        Set error state.
        
        Args:
            error_message: Error message
        """
        self.status_label.setText(f"エラー: {error_message}")
        self.status_label.setStyleSheet("color: red;")
        self.progress_bar.setVisible(False)
        self.clear_btn.setEnabled(True)
        
        # Clear file buttons
        self._clear_file_buttons()
        self.no_files_label.show()
        self.no_files_label.setText("エラーのため出力ファイルはありません")
        
    def _create_file_button(self, format_type: str, file_path: Path):
        """
        Create a button for opening a file.
        
        Args:
            format_type: File format type
            file_path: Path to the file
        """
        button = QPushButton(f"{format_type.upper()}: {file_path.name}")
        button.clicked.connect(lambda: self._open_file(file_path))
        self.files_layout.addWidget(button)
        
    def _clear_file_buttons(self):
        """Clear all file buttons."""
        # Remove all widgets except the no_files_label
        for i in reversed(range(self.files_layout.count())):
            widget = self.files_layout.itemAt(i).widget()
            if widget != self.no_files_label:
                widget.deleteLater()
                
    def _open_file(self, file_path: Path):
        """
        Open file in default application.
        
        Args:
            file_path: Path to file
        """
        try:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(file_path)))
        except Exception as e:
            QMessageBox.critical(
                self, 
                "エラー", 
                f"ファイルを開けませんでした:\n{e}"
            )
            
    def _open_folder(self):
        """Open output folder."""
        if not self.output_files:
            return
            
        # Get folder from first file
        folder = next(iter(self.output_files.values())).parent
        
        try:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))
        except Exception as e:
            QMessageBox.critical(
                self, 
                "エラー", 
                f"フォルダを開けませんでした:\n{e}"
            )
            
    def _clear(self):
        """Clear results."""
        self.status_label.setText("待機中...")
        self.status_label.setStyleSheet("color: black;")
        self.progress_bar.setVisible(False)
        self.output_files.clear()
        
        # Clear log area
        self.log_area.clear()
        
        # Clear file buttons
        self._clear_file_buttons()
        self.no_files_label.show()
        self.no_files_label.setText("まだファイルが出力されていません")
        
        # Disable action buttons
        self.open_folder_btn.setEnabled(False)
        self.clear_btn.setEnabled(False)
        
        # Emit signal
        self.clear_requested.emit()