"""
Activity Log Widget untuk menampilkan log aktivitas realtime.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QTextEdit, QPushButton, QComboBox, QScrollArea
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QColor


class ActivityLogWidget(QWidget):
    """Widget untuk menampilkan activity log."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(350)
        self.init_ui()
        
    def init_ui(self):
        """Inisialisasi UI activity log."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Header
        header_frame = QFrame()
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(15, 10, 15, 10)
        
        self.title_label = QLabel("📊 Activity Log")
        self.title_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        header_layout.addWidget(self.title_label)
        
        header_layout.addStretch()
        
        # Filter combo
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["All", "Info", "Success", "Warning", "Error"])
        self.filter_combo.setFixedSize(100, 24)
        self.filter_combo.currentTextChanged.connect(self.filter_logs)
        header_layout.addWidget(self.filter_combo)
        
        # Clear button
        clear_btn = QPushButton("🗑️ Clear")
        clear_btn.setFixedSize(70, 24)
        clear_btn.clicked.connect(self.clear_logs)
        header_layout.addWidget(clear_btn)
        
        layout.addWidget(header_frame)
        
        # Log text area
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Consolas", 9))
        self.log_text.setStyleSheet("""
            QTextEdit {
                background-color: #1a1a2e;
                color: #eee;
                border: none;
            }
        """)
        layout.addWidget(self.log_text)
        
        # Auto-scroll timer
        self.auto_scroll = True
        
    def add_log(self, message: str, level: str = "INFO"):
        """
        Tambahkan log entry.
        
        Args:
            message: Pesan log
            level: Level log (INFO, SUCCESS, WARNING, ERROR)
        """
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Color coding berdasarkan level
        colors = {
            "INFO": "#5dade2",      # Biru
            "SUCCESS": "#58d68d",   # Hijau
            "WARNING": "#f5b041",   # Kuning/Orange
            "ERROR": "#ec7063"      # Merah
        }
        
        color = colors.get(level.upper(), "#eee")
        
        # Format log entry dengan HTML untuk warna
        log_entry = f'<span style="color: #888;">[{timestamp}]</span> <span style="color: {color}; font-weight: bold;">[{level}]</span> {message}<br>'
        
        self.log_text.append(log_entry)
        
        # Auto-scroll ke bawah
        if self.auto_scroll:
            scrollbar = self.log_text.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())
            
    def filter_logs(self, filter_text: str):
        """Filter log berdasarkan level."""
        # Implementasi filtering bisa ditambahkan di sini
        # Untuk sekarang hanya placeholder
        pass
        
    def clear_logs(self):
        """Bersihkan semua log."""
        self.log_text.clear()
        self.add_log("Log cleared", "INFO")
        
    def log_info(self, message: str):
        """Log info message."""
        self.add_log(message, "INFO")
        
    def log_success(self, message: str):
        """Log success message."""
        self.add_log(message, "SUCCESS")
        
    def log_warning(self, message: str):
        """Log warning message."""
        self.add_log(message, "WARNING")
        
    def log_error(self, message: str):
        """Log error message."""
        self.add_log(message, "ERROR")
