"""
Preview Panel untuk menampilkan preview file.
Support: Image, Video, PDF, Text
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QScrollArea, QFrame,
    QTextEdit, QStackedWidget, QPushButton, QHBoxLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap


class PreviewPanelWidget(QWidget):
    """Panel untuk preview file."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(300)
        self.init_ui()
        
    def init_ui(self):
        """Inisialisasi UI preview panel."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Header
        header_frame = QFrame()
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(15, 10, 15, 10)
        
        self.title_label = QLabel("📄 Preview")
        self.title_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        header_layout.addWidget(self.title_label)
        
        header_layout.addStretch()
        
        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(24, 24)
        close_btn.clicked.connect(self.clear_preview)
        header_layout.addWidget(close_btn)
        
        layout.addWidget(header_frame)
        
        # Stacked widget untuk不同类型的 preview
        self.stack = QStackedWidget()
        
        # Empty state
        empty_widget = QWidget()
        empty_layout = QVBoxLayout(empty_widget)
        empty_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_label = QLabel("📋\n\nPilih file untuk preview")
        empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_label.setStyleSheet("color: #888; font-size: 14px;")
        empty_layout.addWidget(empty_label)
        self.stack.addWidget(empty_widget)
        
        # Image preview
        self.image_widget = self.create_image_preview()
        self.stack.addWidget(self.image_widget)
        
        # Video preview placeholder
        self.video_widget = self.create_video_preview()
        self.stack.addWidget(self.video_widget)
        
        # PDF preview placeholder
        self.pdf_widget = self.create_pdf_preview()
        self.stack.addWidget(self.pdf_widget)
        
        # Text preview
        self.text_widget = self.create_text_preview()
        self.stack.addWidget(self.text_widget)
        
        layout.addWidget(self.stack)
        
    def create_image_preview(self):
        """Widget untuk preview image."""
        widget = QFrame()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Scroll area untuk image
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scroll.setWidget(self.image_label)
        
        layout.addWidget(scroll)
        
        return widget
        
    def create_video_preview(self):
        """Widget untuk preview video (placeholder)."""
        widget = QFrame()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        label = QLabel("🎬\n\nVideo Player\n(Placeholder - akan diimplementasikan dengan VLC/QtMultimedia)")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("color: #888; font-size: 14px;")
        layout.addWidget(label)
        
        return widget
        
    def create_pdf_preview(self):
        """Widget untuk preview PDF (placeholder)."""
        widget = QFrame()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        label = QLabel("📕\n\nPDF Viewer\n(Placeholder - akan diimplementasikan dengan PyMuPDF)")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("color: #888; font-size: 14px;")
        layout.addWidget(label)
        
        return widget
        
    def create_text_preview(self):
        """Widget untuk preview text."""
        widget = QFrame()
        layout = QVBoxLayout(widget)
        
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setFont(QFont("Consolas", 10))
        layout.addWidget(self.text_edit)
        
        return widget
        
    def show_image(self, image_path: str):
        """Tampilkan preview image."""
        pixmap = QPixmap(image_path)
        if not pixmap.isNull():
            # Scale untuk fit
            scaled = pixmap.scaled(
                self.image_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.image_label.setPixmap(scaled)
            self.stack.setCurrentIndex(1)
            self.title_label.setText("🖼️ Image Preview")
            
    def show_video(self, video_path: str):
        """Tampilkan preview video."""
        # Placeholder - akan diimplementasikan
        self.stack.setCurrentIndex(2)
        self.title_label.setText("🎬 Video Preview")
        
    def show_pdf(self, pdf_path: str):
        """Tampilkan preview PDF."""
        # Placeholder - akan diimplementasikan
        self.stack.setCurrentIndex(3)
        self.title_label.setText("📕 PDF Preview")
        
    def show_text(self, content: str, filename: str = ""):
        """Tampilkan preview text."""
        self.text_edit.setPlainText(content)
        self.stack.setCurrentIndex(4)
        ext = filename.split('.')[-1].upper() if filename else "TXT"
        self.title_label.setText(f"📄 {ext} Preview")
        
    def clear_preview(self):
        """Bersihkan preview."""
        self.stack.setCurrentIndex(0)
        self.title_label.setText("📄 Preview")
        self.text_edit.clear()
        self.image_label.clear()
