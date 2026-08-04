"""
Main window for Telegram Backup application.
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QStatusBar, QToolBar, QMenuBar, QMenu, QSystemTrayIcon,
    QMessageBox, QFileDialog, QLabel, QFrame
)
from PyQt6.QtCore import Qt, QTimer, QSize
from PyQt6.QtGui import QIcon, QAction, QActionGroup

from ui.login_dialog import LoginDialog
from ui.file_manager import FileManagerWidget
from ui.sidebar import SidebarWidget
from ui.preview_panel import PreviewPanelWidget
from ui.activity_log import ActivityLogWidget
from ui.settings_dialog import SettingsDialog
from utils.config import Config


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self, config: Config):
        super().__init__()
        
        self.config = config
        self.telegram_client = None
        self.session = None
        
        # Initialize UI
        self._init_ui()
        self._init_menu()
        self._init_toolbar()
        self._init_statusbar()
        self._init_connections()
        
        # Check if login is needed
        QTimer.singleShot(500, self._check_login)
    
    def _init_ui(self):
        """Initialize user interface."""
        self.setWindowTitle("Telegram Backup")
        self.setMinimumSize(1200, 800)
        
        # Create central widget
        central_widget = QFrame()
        central_widget.setObjectName("centralWidget")
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Create splitter for sidebar and main content
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Sidebar
        self.sidebar = SidebarWidget(self)
        splitter.addWidget(self.sidebar)
        
        # Main content area
        main_content = QWidget()
        main_content_layout = QVBoxLayout(main_content)
        main_content_layout.setContentsMargins(0, 0, 0, 0)
        main_content_layout.setSpacing(0)
        
        # File manager
        self.file_manager = FileManagerWidget(self)
        main_content_layout.addWidget(self.file_manager)
        
        splitter.addWidget(main_content)
        
        # Preview panel (collapsible)
        self.preview_panel = PreviewPanelWidget(self)
        self.preview_panel.setMaximumWidth(400)
        self.preview_panel.setMinimumWidth(300)
        splitter.addWidget(self.preview_panel)
        
        # Set splitter sizes
        splitter.setSizes([250, 950, 0])  # Preview panel hidden by default
        
        main_layout.addWidget(splitter)
        
        # Activity log (docked at bottom, optional)
        self.activity_log = ActivityLogWidget(self)
    
    def _init_menu(self):
        """Initialize menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        
        upload_action = file_menu.addAction("&Upload Files")
        upload_action.setShortcut("Ctrl+U")
        upload_action.triggered.connect(self.file_manager.upload_files)
        
        download_action = file_menu.addAction("&Download Selected")
        download_action.setShortcut("Ctrl+D")
        download_action.triggered.connect(self.file_manager.download_selected)
        
        file_menu.addSeparator()
        
        settings_action = file_menu.addAction("&Settings")
        settings_action.setShortcut("Ctrl+,")
        settings_action.triggered.connect(self._show_settings)
        
        file_menu.addSeparator()
        
        exit_action = file_menu.addAction("E&xit")
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        
        # Edit menu
        edit_menu = menubar.addMenu("&Edit")
        
        refresh_action = edit_menu.addAction("&Refresh")
        refresh_action.setShortcut("F5")
        refresh_action.triggered.connect(self.file_manager.refresh)
        
        edit_menu.addSeparator()
        
        select_all_action = edit_menu.addAction("Select &All")
        select_all_action.setShortcut("Ctrl+A")
        select_all_action.triggered.connect(self.file_manager.select_all)
        
        # View menu
        view_menu = menubar.addMenu("&View")
        
        # Theme toggle group
        theme_group = QActionGroup(self)
        
        dark_theme_action = view_menu.addAction("Dark Theme")
        dark_theme_action.setCheckable(True)
        dark_theme_action.setChecked(self.config.get_theme() == 'dark')
        dark_theme_action.setActionGroup(theme_group)
        dark_theme_action.triggered.connect(lambda: self._set_theme('dark'))
        
        light_theme_action = view_menu.addAction("Light Theme")
        light_theme_action.setCheckable(True)
        light_theme_action.setChecked(self.config.get_theme() == 'light')
        light_theme_action.setActionGroup(theme_group)
        light_theme_action.triggered.connect(lambda: self._set_theme('light'))
        
        view_menu.addSeparator()
        
        preview_action = view_menu.addAction("&Preview Panel")
        preview_action.setShortcut("Ctrl+P")
        preview_action.setCheckable(True)
        preview_action.setChecked(True)
        preview_action.triggered.connect(self._toggle_preview)
        
        # Help menu
        help_menu = menubar.addMenu("&Help")
        
        about_action = help_menu.addAction("&About")
        about_action.triggered.connect(self._show_about)
    
    def _init_toolbar(self):
        """Initialize toolbar."""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(toolbar)
        
        # Upload button
        upload_action = toolbar.addAction("📤 Upload")
        upload_action.triggered.connect(self.file_manager.upload_files)
        
        # Download button
        download_action = toolbar.addAction("📥 Download")
        download_action.triggered.connect(self.file_manager.download_selected)
        
        toolbar.addSeparator()
        
        # Refresh button
        refresh_action = toolbar.addAction("🔄 Refresh")
        refresh_action.triggered.connect(self.file_manager.refresh)
        
        toolbar.addSeparator()
        
        # Settings button
        settings_action = toolbar.addAction("⚙️ Settings")
        settings_action.triggered.connect(self._show_settings)
    
    def _init_statusbar(self):
        """Initialize status bar."""
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)
        
        # Connection status
        self.connection_label = QLabel("Disconnected")
        self.connection_label.setStyleSheet("color: #e94560; font-weight: bold;")
        self.statusbar.addPermanentWidget(self.connection_label)
        
        # File count
        self.file_count_label = QLabel("Files: 0")
        self.statusbar.addPermanentWidget(self.file_count_label)
        
        # Storage used
        self.storage_label = QLabel("Storage: 0 MB")
        self.statusbar.addPermanentWidget(self.storage_label)
        
        # Last sync
        self.sync_label = QLabel("Last sync: Never")
        self.statusbar.addPermanentWidget(self.sync_label)
    
    def _init_connections(self):
        """Initialize signal connections."""
        # Connect file manager signals
        self.file_manager.selection_changed.connect(self._on_selection_changed)
        self.file_manager.file_count_changed.connect(self._on_file_count_changed)
    
    def _init_telegram_client(self):
        """Initialize Telegram client with credentials from config."""
        try:
            from core.telegram_client import TelegramClientWrapper
            
            api_id, api_hash = self.config.get_api_credentials()
            session_path = str(self.config.config_path.parent / 'telegram_session')
            
            self.telegram_client = TelegramClientWrapper(
                session_name=session_path,
                api_id=api_id,
                api_hash=api_hash,
                config=self.config
            )
            
            # Connect signals
            self.telegram_client.connection_status_changed.connect(self.update_connection_status)
            self.telegram_client.sync_completed.connect(self._on_sync_completed)
            
            # Start client
            self.telegram_client.start()
            
            self.activity_log.add_log("Telegram client initialized successfully", "info")
            
        except Exception as e:
            self.activity_log.add_log(f"Failed to initialize Telegram client: {e}", "error")
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to connect to Telegram: {str(e)}"
            )
    
    def _on_sync_completed(self, files_count: int, folders_count: int):
        """Handle sync completed signal."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.update_sync_status(timestamp)
        self.file_manager.refresh()
        self.activity_log.add_log(f"Sync completed: {files_count} files, {folders_count} folders", "success")
    
    def _check_login(self):
        """Check if user is logged in."""
        # TODO: Implement actual login check
        # For now, show login dialog if no credentials
        if not self.config.has_credentials():
            self._show_settings()
    
    def _show_settings(self):
        """Show settings dialog."""
        dialog = SettingsDialog(parent=self, config=self.config.get_all())
        dialog.settings_saved.connect(self._on_settings_saved)
        if dialog.exec():
            # Apply settings changes
            self._set_theme(self.config.get_theme())
    
    def _on_settings_saved(self, settings: dict):
        """Handle settings saved signal."""
        # Save settings to config
        for key, value in settings.items():
            self.config.set_value(key, value)
        
        # Initialize Telegram client if credentials are now available
        if self.config.has_credentials() and self.telegram_client is None:
            self._init_telegram_client()
    
    def _set_theme(self, theme: str):
        """Set application theme."""
        self.config.set_theme(theme)
        # Note: Theme change requires restart for full effect
        QMessageBox.information(
            self,
            "Theme Changed",
            "Theme will be applied after restarting the application."
        )
    
    def _toggle_preview(self, show: bool):
        """Toggle preview panel visibility."""
        if show:
            # Show preview panel
            splitter = self.centralWidget().layout().itemAt(0).widget()
            current_sizes = splitter.sizes()
            if len(current_sizes) >= 3:
                splitter.setSizes([current_sizes[0], current_sizes[1] - 200, 200])
        else:
            # Hide preview panel
            splitter = self.centralWidget().layout().itemAt(0).widget()
            current_sizes = splitter.sizes()
            if len(current_sizes) >= 3:
                splitter.setSizes([current_sizes[0], current_sizes[1] + current_sizes[2], 0])
    
    def _show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About Telegram Backup",
            "<h2>Telegram Backup</h2>"
            "<p>Version 1.0.0</p>"
            "<p>Aplikasi desktop untuk backup dan manajemen file via Telegram.</p>"
            "<p>Lisensi: MIT</p>"
            "<p>© 2024 Telegram Backup Contributors</p>"
        )
    
    def _on_selection_changed(self, selected_count: int):
        """Handle selection change in file manager."""
        if selected_count > 0:
            self.statusbar.showMessage(f"{selected_count} file(s) selected")
    
    def _on_file_count_changed(self, count: int):
        """Handle file count change."""
        self.file_count_label.setText(f"Files: {count}")
    
    def update_connection_status(self, connected: bool):
        """Update connection status in status bar."""
        if connected:
            self.connection_label.setText("Connected")
            self.connection_label.setStyleSheet("color: #4ade80; font-weight: bold;")
        else:
            self.connection_label.setText("Disconnected")
            self.connection_label.setStyleSheet("color: #e94560; font-weight: bold;")
    
    def update_sync_status(self, last_sync: str):
        """Update last sync timestamp."""
        self.sync_label.setText(f"Last sync: {last_sync}")
    
    def closeEvent(self, event):
        """Handle window close event."""
        # Save window geometry
        self.config.set('window_geometry', self.saveGeometry().toBase64().data().decode(), save=False)
        self.config.set('window_state', self.saveState().toBase64().data().decode(), save=False)
        self.config.save()
        
        # Clean up resources
        # TODO: Close database session, disconnect Telegram client
        
        event.accept()
