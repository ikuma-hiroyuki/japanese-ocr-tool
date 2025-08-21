"""Settings dialog for Japanese OCR Tool using PyQt6."""

import os
from pathlib import Path
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFileDialog, QMessageBox, QGroupBox, QFormLayout, QFrame, QWidget
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QDragEnterEvent, QDropEvent


class SettingsDialog(QDialog):
    """Dialog for configuring API settings."""

    # Signal emitted when settings are saved
    settings_saved = pyqtSignal()

    def __init__(self, parent=None):
        """
        Initialize settings dialog.

        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.setWindowTitle("API設定")
        self.setModal(True)
        self.resize(600, 500)

        # Import here to avoid circular imports
        from core.config_manager import ConfigManager
        self.config_manager = ConfigManager()

        self._load_current_settings()
        self._create_widgets()

    def _load_current_settings(self):
        """Load current settings from config manager."""
        self.creds_path = self.config_manager.get_api_key() or ""
        self.bucket_name = self.config_manager.get_gcs_bucket() or ""

    def _create_widgets(self):
        """Create dialog widgets."""
        layout = QVBoxLayout(self)

        # Title
        title = QLabel("API設定")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)

        # Instructions
        instructions = QLabel(
            "Google Cloud Vision APIを使用するために以下の設定が必要です："
        )
        instructions.setWordWrap(True)
        instructions.setStyleSheet("color: #666666; margin-bottom: 10px; font-weight: bold;")
        layout.addWidget(instructions)

        # Settings group
        settings_group = QGroupBox("設定項目")
        settings_layout = QFormLayout(settings_group)

        # Google credentials file with drag and drop
        creds_container = QVBoxLayout()
        
        # File path input and browse button
        creds_layout = QHBoxLayout()
        self.creds_edit = QLineEdit(self.creds_path)
        self.creds_edit.setPlaceholderText("認証キー（JSON）ファイルのパスを選択...")
        creds_layout.addWidget(self.creds_edit)

        creds_browse_btn = QPushButton("参照...")
        creds_browse_btn.clicked.connect(self._browse_credentials)
        creds_layout.addWidget(creds_browse_btn)
        
        creds_container.addLayout(creds_layout)
        
        # Drag and drop area for credentials
        self.creds_drop_frame = QFrame()
        self.creds_drop_frame.setFrameStyle(QFrame.Shape.Box)
        self.creds_drop_frame.setLineWidth(1)
        self.creds_drop_frame.setAcceptDrops(True)
        self.creds_drop_frame.setMinimumHeight(60)
        self.creds_drop_frame.setMaximumHeight(60)
        
        # Style for credentials drop area
        self.creds_drop_frame.setStyleSheet("""
            QFrame {
                border: 1px dashed #cccccc;
                border-radius: 4px;
                background-color: #f9f9f9;
            }
            QFrame:hover {
                border-color: #666666;
                background-color: #f0f0f0;
            }
        """)
        
        # Drop area layout for credentials
        creds_drop_layout = QVBoxLayout(self.creds_drop_frame)
        creds_drop_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Drop instruction label for credentials
        creds_drop_label = QLabel("🔑 認証JSONファイルをドラッグ＆ドロップ")
        creds_drop_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        creds_drop_label.setStyleSheet("color: #666666; font-size: 10pt;")
        creds_drop_layout.addWidget(creds_drop_label)
        
        # Enable drag and drop for credentials
        self.creds_drop_frame.dragEnterEvent = self._creds_drag_enter_event
        self.creds_drop_frame.dragMoveEvent = self._creds_drag_move_event
        self.creds_drop_frame.dropEvent = self._creds_drop_event
        
        creds_container.addWidget(self.creds_drop_frame)
        
        # Create widget to hold the container layout
        creds_widget = QWidget()
        creds_widget.setLayout(creds_container)

        settings_layout.addRow("認証キーファイル:", creds_widget)

        # GCS bucket name
        self.bucket_edit = QLineEdit(self.bucket_name)
        self.bucket_edit.setPlaceholderText("your-bucket-name")
        settings_layout.addRow("GCSバケット名:", self.bucket_edit)

        layout.addWidget(settings_group)

        # Status info
        status_group = QGroupBox("設定状況")
        status_layout = QVBoxLayout(status_group)
        
        self.status_label = QLabel()
        self._update_status()
        status_layout.addWidget(self.status_label)
        
        layout.addWidget(status_group)

        # Help section
        help_group = QGroupBox("セットアップ手順")
        help_layout = QVBoxLayout(help_group)

        help_text = QLabel("""1. Google Cloud Consoleで新しいプロジェクトを作成
2. Cloud Vision APIを有効化
3. Cloud Storageでバケットを作成
4. サービスアカウントを作成し、以下の権限を付与：
   • Cloud Vision API User
   • Storage Object Admin（作成したバケットに対して）
5. サービスアカウントキー（JSON）をダウンロード
6. 上記でダウンロードしたJSONファイルと作成したバケット名を設定""")
        help_text.setWordWrap(True)
        help_text.setStyleSheet("""
            color: black;
            background-color: white;
            font-size: 11pt;
            font-weight: normal;
            padding: 10px;
            border: 1px solid #cccccc;
            border-radius: 4px;
        """)
        help_layout.addWidget(help_text)

        layout.addWidget(help_group)

        # Buttons
        button_layout = QHBoxLayout()

        self.test_btn = QPushButton("接続テスト")
        self.test_btn.clicked.connect(self._test_connection)
        button_layout.addWidget(self.test_btn)

        clear_btn = QPushButton("設定をクリア")
        clear_btn.clicked.connect(self._clear_settings)
        button_layout.addWidget(clear_btn)

        button_layout.addStretch()

        cancel_btn = QPushButton("キャンセル")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        save_btn = QPushButton("保存")
        save_btn.setDefault(True)
        save_btn.clicked.connect(self._save_settings)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 8px 16px;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        button_layout.addWidget(save_btn)

        layout.addLayout(button_layout)

    def _update_status(self):
        """Update configuration status display."""
        has_creds = self.config_manager.has_credentials()
        
        if has_creds:
            self.status_label.setText("✅ API設定が完了しています")
            self.status_label.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.status_label.setText("❌ API設定が必要です")
            self.status_label.setStyleSheet("color: red; font-weight: bold;")

    def _browse_credentials(self):
        """Browse for credentials JSON file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "認証キーファイルを選択",
            "",
            "JSONファイル (*.json);;すべてのファイル (*.*)"
        )

        if file_path:
            self.creds_edit.setText(file_path)

    def _creds_drag_enter_event(self, event: QDragEnterEvent):
        """Handle drag enter event for credentials file."""
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if len(urls) == 1 and urls[0].toLocalFile().lower().endswith('.json'):
                event.acceptProposedAction()
                self.creds_drop_frame.setStyleSheet("""
                    QFrame {
                        border: 1px dashed #4CAF50;
                        border-radius: 4px;
                        background-color: #e8f5e8;
                    }
                """)
            else:
                event.ignore()
        else:
            event.ignore()

    def _creds_drag_move_event(self, event):
        """Handle drag move event for credentials file."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def _creds_drop_event(self, event: QDropEvent):
        """Handle drop event for credentials file."""
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if len(urls) == 1:
                file_path = Path(urls[0].toLocalFile())
                if file_path.suffix.lower() == '.json':
                    self.creds_edit.setText(str(file_path))
                    event.acceptProposedAction()
                else:
                    QMessageBox.warning(
                        self,
                        "警告",
                        "JSONファイルを選択してください"
                    )
                    event.ignore()
            else:
                QMessageBox.warning(
                    self,
                    "警告", 
                    "一度に選択できるファイルは1つだけです"
                )
                event.ignore()
        else:
            event.ignore()

        # Reset drop frame style
        self.creds_drop_frame.setStyleSheet("""
            QFrame {
                border: 1px dashed #cccccc;
                border-radius: 4px;
                background-color: #f9f9f9;
            }
            QFrame:hover {
                border-color: #666666;
                background-color: #f0f0f0;
            }
        """)

    def _test_connection(self):
        """Test the connection with current settings."""
        creds_path = self.creds_edit.text().strip()
        bucket_name = self.bucket_edit.text().strip()

        if not creds_path or not bucket_name:
            QMessageBox.warning(
                self,
                "警告",
                "認証キーファイルとバケット名の両方を入力してください。"
            )
            return

        if not Path(creds_path).exists():
            QMessageBox.critical(
                self,
                "エラー",
                f"認証キーファイルが存在しません:\n{creds_path}"
            )
            return

        try:
            # Temporarily set environment variables for testing
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = creds_path
            os.environ["GCS_BUCKET_NAME"] = bucket_name

            # Test import and initialization
            from core import OCRProcessor
            processor = OCRProcessor(bucket_name)

            QMessageBox.information(
                self,
                "成功",
                "Google Cloud接続テストが成功しました！\n設定が正しく構成されています。"
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                "接続エラー",
                f"Google Cloud接続テストに失敗しました:\n\n{str(e)}\n\n設定を確認してください。"
            )

    def _clear_settings(self):
        """Clear stored settings."""
        reply = QMessageBox.question(
            self,
            "設定をクリア",
            "保存されたAPI設定をすべてクリアしますか？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.config_manager.clear_credentials()
            self.creds_edit.clear()
            self.bucket_edit.clear()
            self._update_status()
            QMessageBox.information(self, "完了", "設定がクリアされました。")

    def _save_settings(self):
        """Save settings using config manager."""
        creds_path = self.creds_edit.text().strip()
        bucket_name = self.bucket_edit.text().strip()

        if not creds_path or not bucket_name:
            QMessageBox.warning(
                self,
                "警告",
                "認証キーファイルとバケット名の両方を入力してください。"
            )
            return

        if not Path(creds_path).exists():
            QMessageBox.critical(
                self,
                "エラー",
                f"認証キーファイルが存在しません:\n{creds_path}"
            )
            return

        try:
            # Save using config manager
            api_key_saved = self.config_manager.set_api_key(creds_path)
            bucket_saved = self.config_manager.set_gcs_bucket(bucket_name)
            
            if api_key_saved and bucket_saved:
                QMessageBox.information(
                    self,
                    "保存完了",
                    "設定が保存されました。"
                )
                
                # Update environment variables for current session
                os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = creds_path
                os.environ["GCS_BUCKET_NAME"] = bucket_name
                
                # Emit signal and close
                self.settings_saved.emit()
                self.accept()
            else:
                QMessageBox.warning(
                    self,
                    "警告",
                    "設定の保存に失敗しました。"
                )

        except Exception as e:
            QMessageBox.critical(
                self,
                "保存エラー",
                f"設定の保存に失敗しました:\n{e}"
            )
