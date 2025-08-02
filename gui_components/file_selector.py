"""File selection component for Japanese OCR Tool using PyQt6."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QLineEdit, QFrame, QFileDialog, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPalette, QDragEnterEvent, QDropEvent
from pathlib import Path
from typing import Optional


class FileSelector(QWidget):
    """PDF file selection widget with drag and drop support."""
    
    # Signal emitted when a file is selected
    file_selected = pyqtSignal(Path)
    
    def __init__(self, parent: Optional[QWidget] = None):
        """
        Initialize file selector.
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.selected_file: Optional[Path] = None
        self._create_widgets()
        
    def _create_widgets(self):
        """Create file selector widgets."""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("PDFファイルの選択")
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # File selection row
        file_row = QHBoxLayout()
        
        # File path display
        self.path_edit = QLineEdit()
        self.path_edit.setReadOnly(True)
        self.path_edit.setPlaceholderText("PDFファイルを選択してください...")
        file_row.addWidget(self.path_edit, 1)
        
        # Browse button
        self.browse_btn = QPushButton("参照...")
        self.browse_btn.clicked.connect(self._browse_file)
        file_row.addWidget(self.browse_btn)
        
        layout.addLayout(file_row)
        
        # Drag and drop area
        self.drop_frame = QFrame()
        self.drop_frame.setFrameStyle(QFrame.Shape.Box)
        self.drop_frame.setLineWidth(2)
        self.drop_frame.setMidLineWidth(1)
        self.drop_frame.setAcceptDrops(True)
        self.drop_frame.setMinimumHeight(80)
        self.drop_frame.setMaximumHeight(80)
        
        # Style for drop area
        self.drop_frame.setStyleSheet("""
            QFrame {
                border: 2px dashed #cccccc;
                border-radius: 8px;
                background-color: #f9f9f9;
            }
            QFrame:hover {
                border-color: #666666;
                background-color: #f0f0f0;
            }
        """)
        
        # Drop area layout
        drop_layout = QVBoxLayout(self.drop_frame)
        drop_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Drop instruction label
        drop_label = QLabel("📄 PDFファイルをここにドラッグ＆ドロップ（またはクリックして選択）")
        drop_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        drop_label.setWordWrap(True)
        drop_label.setStyleSheet("color: #333333; font-weight: bold;")  # 見やすい濃い色
        drop_font = QFont()
        drop_font.setPointSize(10)
        drop_label.setFont(drop_font)
        drop_layout.addWidget(drop_label)
        
        # Make drop frame clickable
        self.drop_frame.mousePressEvent = self._on_drop_area_clicked
        
        # Enable drag and drop
        self.drop_frame.dragEnterEvent = self._drag_enter_event
        self.drop_frame.dragMoveEvent = self._drag_move_event
        self.drop_frame.dropEvent = self._drop_event
        
        layout.addWidget(self.drop_frame)
        
        # File info label
        self.info_label = QLabel()
        self.info_label.setStyleSheet("color: gray;")
        layout.addWidget(self.info_label)
        
    def _browse_file(self):
        """Browse for PDF file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "PDFファイルを選択",
            "",
            "PDFファイル (*.pdf);;すべてのファイル (*.*)"
        )
        
        if file_path:
            self._set_file(Path(file_path))
            
    def _on_drop_area_clicked(self, event):
        """Handle drop area click."""
        self._browse_file()
        
    def _drag_enter_event(self, event: QDragEnterEvent):
        """Handle drag enter event."""
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if len(urls) == 1 and urls[0].toLocalFile().lower().endswith('.pdf'):
                event.acceptProposedAction()
                self.drop_frame.setStyleSheet("""
                    QFrame {
                        border: 2px dashed #4CAF50;
                        border-radius: 8px;
                        background-color: #e8f5e8;
                    }
                """)
            else:
                event.ignore()
        else:
            event.ignore()
            
    def _drag_move_event(self, event):
        """Handle drag move event."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            
    def _drop_event(self, event: QDropEvent):
        """Handle drop event."""
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if len(urls) == 1:
                file_path = Path(urls[0].toLocalFile())
                if file_path.suffix.lower() == '.pdf':
                    self._set_file(file_path)
                    event.acceptProposedAction()
                else:
                    self._show_error("PDFファイルを選択してください")
                    event.ignore()
            else:
                self._show_error("一度に選択できるファイルは1つだけです")
                event.ignore()
        else:
            event.ignore()
            
        # Reset drop frame style
        self.drop_frame.setStyleSheet("""
            QFrame {
                border: 2px dashed #cccccc;
                border-radius: 8px;
                background-color: #f9f9f9;
            }
            QFrame:hover {
                border-color: #666666;
                background-color: #f0f0f0;
            }
        """)
        
    def _set_file(self, file_path: Path):
        """
        Set selected file.
        
        Args:
            file_path: Path to PDF file
        """
        if not file_path.exists():
            self._show_error("ファイルが存在しません")
            return
            
        if file_path.suffix.lower() != ".pdf":
            self._show_error("PDFファイルを選択してください")
            return
            
        self.selected_file = file_path
        self.path_edit.setText(str(file_path))
        
        # Get file info
        size = file_path.stat().st_size
        size_mb = size / 1024 / 1024
        
        # TODO: Get page count (requires PyMuPDF or similar)
        # For now, just show file size
        self.info_label.setText(f"ファイルサイズ: {size_mb:.1f}MB")
        self.info_label.setStyleSheet("color: green;")
        
        # Emit signal
        self.file_selected.emit(file_path)
        
    def _show_error(self, message: str):
        """
        Show error message.
        
        Args:
            message: Error message
        """
        self.info_label.setText(f"エラー: {message}")
        self.info_label.setStyleSheet("color: red;")
        
    def get_selected_file(self) -> Optional[Path]:
        """
        Get selected file path.
        
        Returns:
            Selected file path or None
        """
        return self.selected_file
        
    def clear(self):
        """Clear selection."""
        self.selected_file = None
        self.path_edit.clear()
        self.info_label.clear()
        self.info_label.setStyleSheet("color: gray;")