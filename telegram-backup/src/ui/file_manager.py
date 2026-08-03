"""
File manager widget with table view for displaying and managing files.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableView, QHeaderView,
    QMenu, QFileDialog, QMessageBox, QProgressBar, QLabel,
    QAbstractItemView, QLineEdit, QToolButton
)
from PyQt6.QtCore import Qt, QSortFilterProxyModel, QAbstractTableModel, pyqtSignal, QSize
from PyQt6.QtGui import QIcon, QAction


class FileTableModel(QAbstractTableModel):
    """Table model for file data."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._data = []
        self._headers = ['Nama', 'Ukuran', 'Folder', 'Tanggal', 'Tipe', 'Status']
    
    def rowCount(self, parent=None):
        return len(self._data)
    
    def columnCount(self, parent=None):
        return len(self._headers)
    
    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        
        row = index.row()
        col = index.column()
        
        if role == Qt.ItemDataRole.DisplayRole:
            item = self._data[row]
            if col == 0:
                return item.get('name', '')
            elif col == 1:
                return self._format_size(item.get('size', 0))
            elif col == 2:
                return item.get('folder', '-')
            elif col == 3:
                return item.get('date', '')
            elif col == 4:
                return item.get('type', '')
            elif col == 5:
                return item.get('status', '')
        
        elif role == Qt.ItemDataRole.ToolTipRole:
            item = self._data[row]
            return f"{item.get('name', '')}\nSize: {self._format_size(item.get('size', 0))}"
        
        return None
    
    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return self._headers[section]
            elif orientation == Qt.Orientation.Vertical:
                return str(section + 1)
        return None
    
    def setData(self, index, value, role=Qt.ItemDataRole.EditRole):
        if not index.isValid():
            return False
        
        if role == Qt.ItemDataRole.EditRole:
            row = index.row()
            col = index.column()
            
            if col == 0:
                self._data[row]['name'] = value
            
            self.dataChanged.emit(index, index, [role])
            return True
        
        return False
    
    def flags(self, index):
        if not index.isValid():
            return Qt.ItemFlag.NoItemFlags
        
        return (Qt.ItemFlag.ItemIsEnabled | 
                Qt.ItemFlag.ItemIsSelectable |
                Qt.ItemFlag.ItemIsEditable)
    
    def set_data(self, data):
        """Set table data."""
        self.beginResetModel()
        self._data = data
        self.endResetModel()
    
    def add_row(self, row_data):
        """Add a row to the table."""
        row = len(self._data)
        self.beginInsertRows(None, row, row)
        self._data.append(row_data)
        self.endInsertRows()
    
    def remove_row(self, row):
        """Remove a row from the table."""
        if 0 <= row < len(self._data):
            self.beginRemoveRows(None, row, row)
            del self._data[row]
            self.endRemoveRows()
    
    def get_row(self, row):
        """Get row data."""
        if 0 <= row < len(self._data):
            return self._data[row]
        return None
    
    def clear(self):
        """Clear all data."""
        self.beginResetModel()
        self._data = []
        self.endResetModel()
    
    def _format_size(self, size):
        """Format file size in human-readable format."""
        if size == 0:
            return "0 B"
        
        units = ['B', 'KB', 'MB', 'GB', 'TB']
        unit_index = 0
        size_float = float(size)
        
        while size_float >= 1024 and unit_index < len(units) - 1:
            size_float /= 1024
            unit_index += 1
        
        return f"{size_float:.1f} {units[unit_index]}"


class FileFilterProxy(QSortFilterProxyModel):
    """Proxy model for filtering and sorting files."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._filter_text = ''
        self._filter_type = None
        self._filter_folder = None
    
    def filterAcceptsRow(self, source_row, source_parent):
        """Filter rows based on search criteria."""
        index = self.sourceModel().index(source_row, 0, source_parent)
        name = self.sourceModel().data(index, Qt.ItemDataRole.DisplayRole)
        
        # Text filter
        if self._filter_text and self._filter_text.lower() not in name.lower():
            return False
        
        return True
    
    def set_filter_text(self, text):
        """Set filter text."""
        self._filter_text = text
        self.invalidateFilter()
    
    def set_filter_type(self, file_type):
        """Set file type filter."""
        self._filter_type = file_type
        self.invalidateFilter()
    
    def set_filter_folder(self, folder_id):
        """Set folder filter."""
        self._filter_folder = folder_id
        self.invalidateFilter()


class FileManagerWidget(QWidget):
    """File manager widget with table view."""
    
    selection_changed = pyqtSignal(int)
    file_count_changed = pyqtSignal(int)
    
    def __init__(self, main_window=None):
        super().__init__()
        
        self.main_window = main_window
        self._init_ui()
        self._init_connections()
    
    def _init_ui(self):
        """Initialize UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)
        
        # Toolbar
        toolbar_layout = QHBoxLayout()
        
        # Search box
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("🔍 Cari file...")
        self.search_box.setMaximumWidth(300)
        toolbar_layout.addWidget(self.search_box)
        
        # Filter buttons
        toolbar_layout.addStretch()
        
        # Upload button
        upload_btn = QToolButton()
        upload_btn.setText("📤 Upload")
        upload_btn.clicked.connect(self.upload_files)
        toolbar_layout.addWidget(upload_btn)
        
        # Download button
        download_btn = QToolButton()
        download_btn.setText("📥 Download")
        download_btn.clicked.connect(self.download_selected)
        toolbar_layout.addWidget(download_btn)
        
        # Refresh button
        refresh_btn = QToolButton()
        refresh_btn.setText("🔄 Refresh")
        refresh_btn.clicked.connect(self.refresh)
        toolbar_layout.addWidget(refresh_btn)
        
        layout.addLayout(toolbar_layout)
        
        # Table view
        self.table_view = QTableView()
        self.table_view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_view.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSortingEnabled(True)
        self.table_view.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        
        # Set up model
        self.model = FileTableModel(self)
        self.proxy_model = FileFilterProxy(self)
        self.proxy_model.setSourceModel(self.model)
        self.table_view.setModel(self.proxy_model)
        
        # Configure header
        header = self.table_view.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setStretchLastSection(False)
        
        layout.addWidget(self.table_view)
        
        # Context menu
        self.table_view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table_view.customContextMenuRequested.connect(self._show_context_menu)
    
    def _init_connections(self):
        """Initialize signal connections."""
        self.search_box.textChanged.connect(self._on_search_changed)
        self.table_view.selectionModel().selectionChanged.connect(self._on_selection_changed)
    
    def _on_search_changed(self, text):
        """Handle search text change."""
        self.proxy_model.set_filter_text(text)
    
    def _on_selection_changed(self, selected, deselected):
        """Handle selection change."""
        selected_count = len(self.table_view.selectionModel().selectedRows())
        self.selection_changed.emit(selected_count)
    
    def _show_context_menu(self, pos):
        """Show context menu."""
        menu = QMenu(self)
        
        # Open action
        open_action = menu.addAction("📂 Open")
        open_action.triggered.connect(self._open_selected)
        
        # Download action
        download_action = menu.addAction("📥 Download")
        download_action.triggered.connect(self.download_selected)
        
        menu.addSeparator()
        
        # Rename action
        rename_action = menu.addAction("✏️ Rename")
        rename_action.triggered.connect(self._rename_selected)
        
        # Delete action
        delete_action = menu.addAction("🗑️ Delete")
        delete_action.triggered.connect(self._delete_selected)
        
        menu.addSeparator()
        
        # Properties action
        properties_action = menu.addAction("📋 Properties")
        properties_action.triggered.connect(self._show_properties)
        
        menu.exec(self.table_view.viewport().mapToGlobal(pos))
    
    def upload_files(self):
        """Open file dialog for uploading files."""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Upload Files",
            "",
            "All Files (*)"
        )
        
        if files:
            # TODO: Implement actual upload
            print(f"Uploading {len(files)} files...")
            for file in files:
                print(f"  - {file}")
    
    def download_selected(self):
        """Download selected files."""
        selected_indexes = self.table_view.selectionModel().selectedRows()
        
        if not selected_indexes:
            QMessageBox.information(self, "No Selection", "Please select files to download.")
            return
        
        # Get destination folder
        dest_folder = QFileDialog.getExistingDirectory(
            self,
            "Select Download Folder",
            ""
        )
        
        if dest_folder:
            # TODO: Implement actual download
            print(f"Downloading to {dest_folder}...")
    
    def refresh(self):
        """Refresh file list."""
        # TODO: Implement actual refresh from Telegram
        self.model.clear()
        # Add sample data for demonstration
        sample_data = [
            {'name': 'document.pdf', 'size': 1024*1024, 'folder': 'Documents', 'date': '2024-01-01', 'type': 'PDF', 'status': 'Synced'},
            {'name': 'photo.jpg', 'size': 2*1024*1024, 'folder': 'Images', 'date': '2024-01-02', 'type': 'Image', 'status': 'Synced'},
            {'name': 'video.mp4', 'size': 50*1024*1024, 'folder': 'Videos', 'date': '2024-01-03', 'type': 'Video', 'status': 'Synced'},
        ]
        for row in sample_data:
            self.model.add_row(row)
        
        self.file_count_changed.emit(self.model.rowCount())
    
    def select_all(self):
        """Select all files."""
        self.table_view.selectAll()
    
    def _open_selected(self):
        """Open selected files."""
        # TODO: Implement open/preview
        pass
    
    def _rename_selected(self):
        """Rename selected file."""
        selected_indexes = self.table_view.selectionModel().selectedRows()
        if len(selected_indexes) != 1:
            QMessageBox.information(self, "Invalid Selection", "Please select one file to rename.")
            return
        
        # TODO: Implement rename dialog
        pass
    
    def _delete_selected(self):
        """Delete selected files."""
        selected_indexes = self.table_view.selectionModel().selectedRows()
        
        if not selected_indexes:
            return
        
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete {len(selected_indexes)} file(s)?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # TODO: Implement actual delete
            print("Deleting files...")
    
    def _show_properties(self):
        """Show file properties."""
        selected_indexes = self.table_view.selectionModel().selectedRows()
        
        if len(selected_indexes) != 1:
            return
        
        # TODO: Show properties panel
        pass
    
    def load_files(self, files):
        """Load files into table."""
        self.model.set_data(files)
        self.file_count_changed.emit(len(files))
    
    def get_selected_files(self):
        """Get selected file data."""
        selected_indexes = self.table_view.selectionModel().selectedRows()
        files = []
        
        for index in selected_indexes:
            row = self.proxy_model.mapToSource(index).row()
            file_data = self.model.get_row(row)
            if file_data:
                files.append(file_data)
        
        return files
