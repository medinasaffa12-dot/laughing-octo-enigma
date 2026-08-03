"""
Virtual folder operations for managing virtual folder structure.
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_
import os
from datetime import datetime

from database.models import VirtualFolder, VirtualFile


class VirtualFolderManager:
    """Manager class for virtual folder CRUD operations."""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_folder(self, name: str, parent_id: Optional[int] = None) -> VirtualFolder:
        """Create a new virtual folder."""
        # Get parent path if exists
        if parent_id:
            parent = self.session.query(VirtualFolder).filter_by(id=parent_id).first()
            if not parent:
                raise ValueError(f"Parent folder with id {parent_id} not found")
            path = f"{parent.path}/{name}"
        else:
            path = f"/{name}"
        
        # Check if folder already exists
        existing = self.session.query(VirtualFolder).filter_by(path=path).first()
        if existing:
            raise ValueError(f"Folder already exists at path: {path}")
        
        folder = VirtualFolder(name=name, parent_id=parent_id, path=path)
        self.session.add(folder)
        self.session.commit()
        self.session.refresh(folder)
        return folder
    
    def get_folder(self, folder_id: int) -> Optional[VirtualFolder]:
        """Get folder by ID."""
        return self.session.query(VirtualFolder).filter_by(id=folder_id).first()
    
    def get_folder_by_path(self, path: str) -> Optional[VirtualFolder]:
        """Get folder by path."""
        return self.session.query(VirtualFolder).filter_by(path=path).first()
    
    def get_root_folders(self) -> List[VirtualFolder]:
        """Get all root folders (no parent)."""
        return self.session.query(VirtualFolder).filter_by(parent_id=None).all()
    
    def get_child_folders(self, parent_id: int) -> List[VirtualFolder]:
        """Get child folders of a parent folder."""
        return self.session.query(VirtualFolder).filter_by(parent_id=parent_id).all()
    
    def get_all_folders(self) -> List[VirtualFolder]:
        """Get all folders."""
        return self.session.query(VirtualFolder).all()
    
    def rename_folder(self, folder_id: int, new_name: str) -> VirtualFolder:
        """Rename a folder."""
        folder = self.get_folder(folder_id)
        if not folder:
            raise ValueError(f"Folder with id {folder_id} not found")
        
        # Calculate new path
        if folder.parent:
            new_path = f"{folder.parent.path}/{new_name}"
        else:
            new_path = f"/{new_name}"
        
        # Check if new path already exists
        existing = self.session.query(VirtualFolder).filter_by(path=new_path).first()
        if existing and existing.id != folder_id:
            raise ValueError(f"Folder already exists at path: {new_path}")
        
        folder.name = new_name
        folder.path = new_path
        folder.updated_at = datetime.utcnow()
        
        # Update all child paths recursively
        self._update_child_paths(folder)
        
        self.session.commit()
        self.session.refresh(folder)
        return folder
    
    def _update_child_paths(self, parent_folder: VirtualFolder):
        """Recursively update paths of child folders."""
        for child in parent_folder.children:
            child.path = f"{parent_folder.path}/{child.name}"
            child.updated_at = datetime.utcnow()
            self._update_child_paths(child)
    
    def move_folder(self, folder_id: int, new_parent_id: Optional[int]) -> VirtualFolder:
        """Move a folder to a new parent."""
        folder = self.get_folder(folder_id)
        if not folder:
            raise ValueError(f"Folder with id {folder_id} not found")
        
        # Cannot move folder into itself or its descendants
        if new_parent_id:
            new_parent = self.get_folder(new_parent_id)
            if new_parent:
                # Check if new parent is a descendant
                current = new_parent
                while current:
                    if current.id == folder_id:
                        raise ValueError("Cannot move folder into itself or its descendants")
                    current = current.parent
        
        old_path = folder.path
        
        # Update parent
        folder.parent_id = new_parent_id
        
        # Update path
        if new_parent_id:
            new_parent = self.get_folder(new_parent_id)
            folder.path = f"{new_parent.path}/{folder.name}"
        else:
            folder.path = f"/{folder.name}"
        
        folder.updated_at = datetime.utcnow()
        
        # Update all child paths
        self._update_child_paths(folder)
        
        self.session.commit()
        self.session.refresh(folder)
        return folder
    
    def delete_folder(self, folder_id: int, delete_files: bool = False) -> bool:
        """Delete a folder and optionally its files."""
        folder = self.get_folder(folder_id)
        if not folder:
            raise ValueError(f"Folder with id {folder_id} not found")
        
        if delete_files:
            # Delete all files in this folder
            for file in folder.files:
                self.session.delete(file)
        
        # Delete folder (cascade will delete children)
        self.session.delete(folder)
        self.session.commit()
        return True
    
    def get_folder_tree(self) -> List[Dict[str, Any]]:
        """Get folder tree structure as nested dictionaries."""
        root_folders = self.get_root_folders()
        return [self._folder_to_dict(folder) for folder in root_folders]
    
    def _folder_to_dict(self, folder: VirtualFolder) -> Dict[str, Any]:
        """Convert folder to dictionary with children."""
        return {
            'id': folder.id,
            'name': folder.name,
            'path': folder.path,
            'parent_id': folder.parent_id,
            'created_at': folder.created_at.isoformat() if folder.created_at else None,
            'children': [self._folder_to_dict(child) for child in folder.children]
        }
    
    def search_folders(self, query: str) -> List[VirtualFolder]:
        """Search folders by name."""
        return self.session.query(VirtualFolder).filter(
            VirtualFolder.name.ilike(f"%{query}%")
        ).all()


class VirtualFileManager:
    """Manager class for virtual file operations."""
    
    def __init__(self, session: Session):
        self.session = session
    
    def add_file(self, telegram_message_id: int, telegram_chat_id: int, 
                 file_name: str, file_size: int, file_type: str = '',
                 mime_type: str = '', folder_id: Optional[int] = None) -> VirtualFile:
        """Add a new virtual file."""
        file = VirtualFile(
            telegram_message_id=telegram_message_id,
            telegram_chat_id=telegram_chat_id,
            file_name=file_name,
            file_size=file_size,
            file_type=file_type,
            mime_type=mime_type,
            folder_id=folder_id
        )
        self.session.add(file)
        self.session.commit()
        self.session.refresh(file)
        return file
    
    def get_file(self, file_id: int) -> Optional[VirtualFile]:
        """Get file by ID."""
        return self.session.query(VirtualFile).filter_by(id=file_id).first()
    
    def get_files_by_folder(self, folder_id: Optional[int]) -> List[VirtualFile]:
        """Get all files in a folder."""
        return self.session.query(VirtualFile).filter_by(folder_id=folder_id).all()
    
    def get_all_files(self) -> List[VirtualFile]:
        """Get all files."""
        return self.session.query(VirtualFile).all()
    
    def update_file(self, file_id: int, **kwargs) -> Optional[VirtualFile]:
        """Update file properties."""
        file = self.get_file(file_id)
        if not file:
            return None
        
        for key, value in kwargs.items():
            if hasattr(file, key):
                setattr(file, key, value)
        
        self.session.commit()
        self.session.refresh(file)
        return file
    
    def delete_file(self, file_id: int) -> bool:
        """Delete a virtual file."""
        file = self.get_file(file_id)
        if not file:
            return False
        
        self.session.delete(file)
        self.session.commit()
        return True
    
    def move_file(self, file_id: int, new_folder_id: Optional[int]) -> Optional[VirtualFile]:
        """Move file to a different folder."""
        return self.update_file(file_id, folder_id=new_folder_id)
    
    def toggle_favorite(self, file_id: int) -> Optional[VirtualFile]:
        """Toggle favorite status of a file."""
        file = self.get_file(file_id)
        if not file:
            return None
        
        file.is_favorite = not file.is_favorite
        self.session.commit()
        self.session.refresh(file)
        return file
    
    def get_favorites(self) -> List[VirtualFile]:
        """Get all favorite files."""
        return self.session.query(VirtualFile).filter_by(is_favorite=True).all()
    
    def search_files(self, query: str, folder_id: Optional[int] = None,
                     file_type: Optional[str] = None,
                     min_size: Optional[int] = None,
                     max_size: Optional[int] = None) -> List[VirtualFile]:
        """Search files with filters."""
        filters = [VirtualFile.file_name.ilike(f"%{query}%")]
        
        if folder_id is not None:
            filters.append(VirtualFile.folder_id == folder_id)
        
        if file_type:
            filters.append(VirtualFile.file_type == file_type)
        
        if min_size is not None:
            filters.append(VirtualFile.file_size >= min_size)
        
        if max_size is not None:
            filters.append(VirtualFile.file_size <= max_size)
        
        return self.session.query(VirtualFile).filter(and_(*filters)).all()
    
    def get_file_by_telegram_id(self, message_id: int, chat_id: int) -> Optional[VirtualFile]:
        """Get file by Telegram message ID and chat ID."""
        return self.session.query(VirtualFile).filter_by(
            telegram_message_id=message_id,
            telegram_chat_id=chat_id
        ).first()
