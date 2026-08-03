"""
Sidebar widget with folder tree and favorites.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTreeWidget, QTreeWidgetItem, QLabel,
    QMenu, QLineEdit, QToolButton, QHBoxLayout, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction


class SidebarWidget(QWidget):
    """Sidebar widget with folder tree and favorites."""
    
    folder_selected = pyqtSignal(int)  # folder_id
    favorite_selected = pyqtSignal()
    
    def __init__(self, main_window=None):
        super().__init__()
        
        self.main_window = main_window
        self.setMinimumWidth(200)
        self.setMaximumWidth(350)
        
        self._init_ui()
    
    def _init_ui(self):
        """Initialize UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)
        
        # Header
        header_label = QLabel("📁 Folders")
        header_label.setStyleSheet("font-size: 14px; font-weight: bold; padding: 4px;")
        layout.addWidget(header_label)
        
        # Search box
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("🔍 Search folders...")
        layout.addWidget(self.search_box)
        
        # Toolbar
        toolbar_layout = QHBoxLayout()
        
        new_folder_btn = QToolButton()
        new_folder_btn.setText("➕ New")
        new_folder_btn.clicked.connect(self._create_new_folder)
        toolbar_layout.addWidget(new_folder_btn)
        
        toolbar_layout.addStretch()
        
        layout.addLayout(toolbar_layout)
        
        # Folder tree
        self.folder_tree = QTreeWidget()
        self.folder_tree.setHeaderHidden(True)
        self.folder_tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.folder_tree.customContextMenuRequested.connect(self._show_context_menu)
        self.folder_tree.itemClicked.connect(self._on_item_clicked)
        self.folder_tree.itemDoubleClicked.connect(self._on_item_double_clicked)
        
        # Add root item
        root_item = QTreeWidgetItem(["📁 Root"])
        root_item.setData(0, Qt.ItemDataRole.UserRole, {'type': 'root', 'id': None})
        self.folder_tree.addTopLevelItem(root_item)
        root_item.setExpanded(True)
        
        layout.addWidget(self.folder_tree)
        
        # Favorites section
        favorites_label = QLabel("⭐ Favorites")
        favorites_label.setStyleSheet("font-size: 14px; font-weight: bold; padding: 4px; margin-top: 8px;")
        layout.addWidget(favorites_label)
        
        self.favorites_list = QTreeWidget()
        self.favorites_list.setHeaderHidden(True)
        self.favorites_list.setMaximumHeight(200)
        self.favorites_list.itemClicked.connect(self._on_favorite_clicked)
        
        layout.addWidget(self.favorites_list)
        
        # Load sample data
        self._load_sample_folders()
    
    def _load_sample_folders(self):
        """Load sample folders for demonstration."""
        root_item = self.folder_tree.topLevelItem(0)
        
        # Sample folders
        folders = [
            ("📁 Documents", {'type': 'folder', 'id': 1}),
            ("📁 Images", {'type': 'folder', 'id': 2}),
            ("📁 Videos", {'type': 'folder', 'id': 3}),
            ("📁 Music", {'type': 'folder', 'id': 4}),
        ]
        
        for name, data in folders:
            item = QTreeWidgetItem([name])
            item.setData(0, Qt.ItemDataRole.UserRole, data)
            root_item.addChild(item)
        
        # Subfolders for Documents
        docs_item = root_item.child(0)
        subfolders = [
            ("📁 Work", {'type': 'folder', 'id': 11}),
            ("📁 Personal", {'type': 'folder', 'id': 12}),
        ]
        
        for name, data in subfolders:
            item = QTreeWidgetItem([name])
            item.setData(0, Qt.ItemDataRole.UserRole, data)
            docs_item.addChild(item)
    
    def _create_new_folder(self):
        """Create new folder."""
        # TODO: Implement create folder dialog
        QMessageBox.information(self, "New Folder", "Create folder dialog will be implemented.")
    
    def _show_context_menu(self, pos):
        """Show context menu for folder tree."""
        item = self.folder_tree.itemAt(pos)
        if not item:
            return
        
        menu = QMenu(self)
        
        # Open action
        open_action = menu.addAction("📂 Open")
        open_action.triggered.connect(lambda: self._open_folder(item))
        
        menu.addSeparator()
        
        # Rename action
        rename_action = menu.addAction("✏️ Rename")
        rename_action.triggered.connect(lambda: self._rename_folder(item))
        
        # Delete action
        delete_action = menu.addAction("🗑️ Delete")
        delete_action.triggered.connect(lambda: self._delete_folder(item))
        
        menu.exec(self.folder_tree.viewport().mapToGlobal(pos))
    
    def _on_item_clicked(self, item, column):
        """Handle folder item click."""
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if data and data.get('type') == 'folder':
            self.folder_selected.emit(data.get('id'))
    
    def _on_item_double_clicked(self, item, column):
        """Handle folder item double-click (expand/collapse)."""
        if item.childCount() > 0:
            item.setExpanded(not item.isExpanded())
    
    def _on_favorite_clicked(self, item, column):
        """Handle favorite item click."""
        self.favorite_selected.emit()
    
    def _open_folder(self, item):
        """Open folder."""
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if data and data.get('type') == 'folder':
            self.folder_selected.emit(data.get('id'))
    
    def _rename_folder(self, item):
        """Rename folder."""
        # TODO: Implement rename dialog
        pass
    
    def _delete_folder(self, item):
        """Delete folder."""
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete '{item.text(0)}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            parent = item.parent()
            if parent:
                parent.removeChild(item)
            else:
                index = self.folder_tree.indexOfTopLevelItem(item)
                self.folder_tree.takeTopLevelItem(index)
    
    def add_folder(self, name, folder_id, parent_id=None):
        """Add a folder to the tree."""
        root_item = self.folder_tree.topLevelItem(0)
        
        item = QTreeWidgetItem([f"📁 {name}"])
        item.setData(0, Qt.ItemDataRole.UserRole, {'type': 'folder', 'id': folder_id})
        
        if parent_id is None:
            root_item.addChild(item)
        else:
            # Find parent folder
            parent_item = self._find_folder_by_id(parent_id)
            if parent_item:
                parent_item.addChild(item)
    
    def _find_folder_by_id(self, folder_id):
        """Find folder item by ID."""
        def search_items(parent):
            for i in range(parent.childCount()):
                child = parent.child(i)
                data = child.data(0, Qt.ItemDataRole.UserRole)
                if data and data.get('id') == folder_id:
                    return child
                
                result = search_items(child)
                if result:
                    return result
            
            return None
        
        root_item = self.folder_tree.topLevelItem(0)
        return search_items(root_item)
    
    def load_favorites(self, favorites):
        """Load favorite files."""
        self.favorites_list.clear()
        
        for fav in favorites:
            item = QTreeWidgetItem([f"⭐ {fav.get('name', '')}"])
            item.setData(0, Qt.ItemDataRole.UserRole, fav)
            self.favorites_list.addTopLevelItem(item)
