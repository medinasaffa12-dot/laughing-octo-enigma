"""
Settings Dialog untuk konfigurasi aplikasi.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QFormLayout, QFrame, QComboBox, QFileDialog,
    QCheckBox, QSpinBox, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class SettingsDialog(QDialog):
    """Dialog settings untuk konfigurasi aplikasi."""
    
    settings_saved = pyqtSignal(dict)
    
    def __init__(self, parent=None, config: dict = None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setModal(True)
        self.setMinimumWidth(500)
        
        self.config = config or {}
        self.init_ui()
        
    def init_ui(self):
        """Inisialisasi UI settings."""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Header
        header_label = QLabel("⚙️ Settings")
        header_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header_label)
        
        # Form settings
        form_widget = QFrame()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(15)
        form_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        
        # API ID
        self.api_id_input = QLineEdit()
        self.api_id_input.setPlaceholderText("API ID dari my.telegram.org")
        self.api_id_input.setMinimumHeight(40)
        self.api_id_input.setText(self.config.get('api_id', ''))
        form_layout.addRow("API ID:", self.api_id_input)
        
        # API Hash
        self.api_hash_input = QLineEdit()
        self.api_hash_input.setPlaceholderText("API Hash dari my.telegram.org")
        self.api_hash_input.setMinimumHeight(40)
        self.api_hash_input.setText(self.config.get('api_hash', ''))
        form_layout.addRow("API Hash:", self.api_hash_input)
        
        # Theme
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["dark", "light"])
        current_theme = self.config.get('theme', 'dark')
        self.theme_combo.setCurrentText(current_theme.lower())
        self.theme_combo.setMinimumHeight(40)
        form_layout.addRow("Theme:", self.theme_combo)
        
        # Language
        self.language_combo = QComboBox()
        self.language_combo.addItems(["Indonesian", "English"])
        current_lang = self.config.get('language', 'id')
        # Map language codes to display names
        lang_map = {'id': 'Indonesian', 'en': 'English'}
        display_lang = lang_map.get(current_lang, current_lang)
        if display_lang not in ['Indonesian', 'English']:
            display_lang = 'Indonesian'
        self.language_combo.setCurrentText(display_lang)
        self.language_combo.setMinimumHeight(40)
        form_layout.addRow("Language:", self.language_combo)
        
        # Download Folder
        download_layout = QHBoxLayout()
        self.download_folder_input = QLineEdit()
        self.download_folder_input.setPlaceholderText("Pilih folder download")
        self.download_folder_input.setMinimumHeight(40)
        self.download_folder_input.setText(self.config.get('download_folder', ''))
        download_layout.addWidget(self.download_folder_input)
        
        browse_btn = QPushButton("Browse...")
        browse_btn.setMinimumHeight(40)
        browse_btn.clicked.connect(self.browse_download_folder)
        download_layout.addWidget(browse_btn)
        
        form_layout.addRow("Download Folder:", download_layout)
        
        # Auto Login
        self.auto_login_check = QCheckBox("Auto Login saat aplikasi dibuka")
        self.auto_login_check.setChecked(self.config.get('auto_login', False))
        form_layout.addRow("", self.auto_login_check)
        
        # Max Retry
        self.max_retry_spin = QSpinBox()
        self.max_retry_spin.setRange(1, 100)
        self.max_retry_spin.setValue(self.config.get('max_retry', 10))
        self.max_retry_spin.setMinimumHeight(40)
        form_layout.addRow("Max Retry:", self.max_retry_spin)
        
        # Chunk Size (KB)
        self.chunk_size_spin = QSpinBox()
        self.chunk_size_spin.setRange(64, 2048)
        self.chunk_size_spin.setValue(self.config.get('chunk_size', 512))
        self.chunk_size_spin.setMinimumHeight(40)
        self.chunk_size_spin.setSuffix(" KB")
        form_layout.addRow("Chunk Size:", self.chunk_size_spin)
        
        layout.addWidget(form_widget)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setMinimumHeight(40)
        cancel_btn.setMinimumWidth(100)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Save")
        save_btn.setMinimumHeight(40)
        save_btn.setMinimumWidth(100)
        save_btn.clicked.connect(self.save_settings)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
        
    def browse_download_folder(self):
        """Browse folder untuk download."""
        folder = QFileDialog.getExistingDirectory(
            self, 
            "Pilih Folder Download",
            self.download_folder_input.text() or ""
        )
        if folder:
            self.download_folder_input.setText(folder)
            
    def save_settings(self):
        """Simpan settings."""
        api_id = self.api_id_input.text().strip()
        api_hash = self.api_hash_input.text().strip()
        
        if not api_id or not api_hash:
            QMessageBox.warning(
                self, 
                "Error", 
                "API ID dan API Hash harus diisi!"
            )
            return
            
        settings = {
            'api_id': api_id,
            'api_hash': api_hash,
            'theme': self.theme_combo.currentText().lower(),
            'language': 'id' if self.language_combo.currentText() == 'Indonesian' else 'en',
            'download_folder': self.download_folder_input.text(),
            'auto_login': self.auto_login_check.isChecked(),
            'max_retry': self.max_retry_spin.value(),
            'chunk_size': self.chunk_size_spin.value() * 1024  # Convert to bytes
        }
        
        self.settings_saved.emit(settings)
        self.accept()
