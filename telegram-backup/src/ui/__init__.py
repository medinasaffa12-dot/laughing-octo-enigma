"""
Placeholder UI components for Telegram Backup application.
These files need to be implemented to complete the application.
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel


class LoginDialog:
    """Login dialog - placeholder."""
    
    def __init__(self, parent=None):
        self.parent = parent
    
    def exec(self):
        print("Login dialog not yet implemented")
        return 0


class PreviewPanelWidget(QWidget):
    """Preview panel widget - placeholder."""
    
    def __init__(self, parent=None):
        super().__init__()
        
        layout = QVBoxLayout(self)
        label = QLabel("📋 Preview Panel\n\nSelect a file to preview")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)


class ActivityLogWidget(QWidget):
    """Activity log widget - placeholder."""
    
    def __init__(self, parent=None):
        super().__init__()
        
        layout = QVBoxLayout(self)
        label = QLabel("📝 Activity Log\n\nNo recent activity")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)


class SettingsDialog:
    """Settings dialog - placeholder."""
    
    def __init__(self, config, parent=None):
        self.config = config
        self.parent = parent
    
    def exec(self):
        print("Settings dialog not yet implemented")
        return 0
