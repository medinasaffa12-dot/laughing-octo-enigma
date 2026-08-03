"""
Main entry point for Telegram Backup application.
"""

import sys
import os
from pathlib import Path

# Add src to path for imports
src_path = Path(__file__).parent / 'src'
sys.path.insert(0, str(src_path))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt, QCoreApplication
from PyQt6.QtGui import QFont

from utils.config import get_config
from ui.main_window import MainWindow


def setup_application() -> QApplication:
    """Set up the Qt application."""
    # Enable high DPI scaling before creating QApplication
    QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QCoreApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    
    app = QApplication(sys.argv)
    
    # Set application info
    app.setApplicationName("Telegram Backup")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("TelegramBackup")
    
    # Set default font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    return app


def apply_theme(app: QApplication, theme: str):
    """Apply theme to application."""
    if theme == 'dark':
        # Dark theme stylesheet
        dark_stylesheet = """
        QMainWindow, QDialog {
            background-color: #1a1a2e;
            color: #ffffff;
        }
        
        QWidget {
            background-color: #1a1a2e;
            color: #ffffff;
        }
        
        QFrame#centralWidget {
            background-color: #1a1a2e;
        }
        
        QHeaderView::section {
            background-color: #16213e;
            color: #ffffff;
            padding: 8px;
            border: none;
            font-weight: bold;
        }
        
        QTableView {
            background-color: #16213e;
            alternate-background-color: #1a1a2e;
            gridline-color: #0f3460;
            border: none;
        }
        
        QTableView::item {
            padding: 8px;
            border: none;
        }
        
        QTableView::item:selected {
            background-color: #0f3460;
        }
        
        QTableView::item:hover {
            background-color: #1f4287;
        }
        
        QScrollBar:vertical {
            background-color: #16213e;
            width: 12px;
            border-radius: 6px;
        }
        
        QScrollBar::handle:vertical {
            background-color: #0f3460;
            border-radius: 6px;
            min-height: 20px;
        }
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0px;
        }
        
        QScrollBar:horizontal {
            background-color: #16213e;
            height: 12px;
            border-radius: 6px;
        }
        
        QScrollBar::handle:horizontal {
            background-color: #0f3460;
            border-radius: 6px;
            min-width: 20px;
        }
        
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
            width: 0px;
        }
        
        QPushButton {
            background-color: #0f3460;
            color: #ffffff;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: bold;
        }
        
        QPushButton:hover {
            background-color: #1f4287;
        }
        
        QPushButton:pressed {
            background-color: #0a2540;
        }
        
        QPushButton:disabled {
            background-color: #2a2a3e;
            color: #666666;
        }
        
        QLineEdit, QTextEdit, QPlainTextEdit {
            background-color: #16213e;
            color: #ffffff;
            border: 1px solid #0f3460;
            border-radius: 4px;
            padding: 8px;
        }
        
        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
            border: 1px solid #e94560;
        }
        
        QComboBox {
            background-color: #16213e;
            color: #ffffff;
            border: 1px solid #0f3460;
            border-radius: 4px;
            padding: 8px;
        }
        
        QComboBox::drop-down {
            border: none;
            width: 20px;
        }
        
        QComboBox QAbstractItemView {
            background-color: #16213e;
            color: #ffffff;
            border: 1px solid #0f3460;
            selection-background-color: #0f3460;
        }
        
        QProgressBar {
            background-color: #16213e;
            border: none;
            border-radius: 4px;
            height: 8px;
            text-align: center;
        }
        
        QProgressBar::chunk {
            background-color: #e94560;
            border-radius: 4px;
        }
        
        QTabWidget::pane {
            border: 1px solid #0f3460;
            border-radius: 4px;
        }
        
        QTabBar::tab {
            background-color: #16213e;
            color: #ffffff;
            padding: 8px 16px;
            border: none;
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
        }
        
        QTabBar::tab:selected {
            background-color: #0f3460;
        }
        
        QMenu {
            background-color: #16213e;
            color: #ffffff;
            border: 1px solid #0f3460;
            border-radius: 4px;
            padding: 8px;
        }
        
        QMenu::item {
            padding: 8px 16px;
        }
        
        QMenu::item:selected {
            background-color: #0f3460;
        }
        
        QToolTip {
            background-color: #16213e;
            color: #ffffff;
            border: 1px solid #0f3460;
            border-radius: 4px;
            padding: 4px;
        }
        
        QLabel {
            color: #ffffff;
        }
        
        QGroupBox {
            border: 1px solid #0f3460;
            border-radius: 4px;
            margin-top: 10px;
            padding-top: 10px;
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px;
        }
        
        QSplitter::handle {
            background-color: #0f3460;
        }
        
        QSplitter::handle:horizontal {
            width: 2px;
        }
        
        QSplitter::handle:vertical {
            height: 2px;
        }
        
        QTreeWidget {
            background-color: #16213e;
            color: #ffffff;
            border: none;
        }
        
        QTreeWidget::item {
            padding: 4px;
        }
        
        QTreeWidget::item:selected {
            background-color: #0f3460;
        }
        
        QTreeWidget::item:hover {
            background-color: #1f4287;
        }
        
        QStatusBar {
            background-color: #16213e;
            color: #ffffff;
            border-top: 1px solid #0f3460;
        }
        
        QToolBar {
            background-color: #16213e;
            border: none;
            padding: 4px;
            spacing: 4px;
        }
        
        QToolButton {
            background-color: transparent;
            color: #ffffff;
            border: none;
            border-radius: 4px;
            padding: 8px;
        }
        
        QToolButton:hover {
            background-color: #0f3460;
        }
        
        QToolButton:pressed {
            background-color: #0a2540;
        }
        """
        app.setStyleSheet(dark_stylesheet)
    else:
        # Light theme stylesheet
        light_stylesheet = """
        QMainWindow, QDialog {
            background-color: #ffffff;
            color: #000000;
        }
        
        QWidget {
            background-color: #ffffff;
            color: #000000;
        }
        
        QHeaderView::section {
            background-color: #f0f0f0;
            color: #000000;
            padding: 8px;
            border: none;
            font-weight: bold;
        }
        
        QTableView {
            background-color: #ffffff;
            alternate-background-color: #f9f9f9;
            gridline-color: #e0e0e0;
            border: none;
        }
        
        QTableView::item:selected {
            background-color: #0078d4;
            color: #ffffff;
        }
        
        QPushButton {
            background-color: #0078d4;
            color: #ffffff;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: bold;
        }
        
        QPushButton:hover {
            background-color: #106ebe;
        }
        
        QProgressBar::chunk {
            background-color: #0078d4;
        }
        """
        app.setStyleSheet(light_stylesheet)


def main():
    """Main entry point."""
    # Get configuration
    config = get_config()
    
    # Create application
    app = setup_application()
    
    # Apply theme
    apply_theme(app, config.get_theme())
    
    # Create and show main window
    window = MainWindow(config)
    window.show()
    
    # Run event loop
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
