"""
Sync manager for synchronizing files between Telegram and local database.
"""

import asyncio
from typing import Optional, Callable, Dict, Any, List, Set
from datetime import datetime
from sqlalchemy.orm import Session

from database.models import VirtualFile
from database.virtual_folder import VirtualFileManager


class SyncManager:
    """Manages synchronization between Telegram and local database."""
    
    def __init__(self, session: Session, telegram_client):
        self.session = session
        self.telegram_client = telegram_client
        self.virtual_file_manager = VirtualFileManager(session)
        
        self.is_syncing = False
        self.last_sync: Optional[datetime] = None
        self.sync_interval = 300  # seconds
        
        # Callbacks
        self.on_sync_start_callback: Optional[Callable] = None
        self.on_sync_progress_callback: Optional[Callable[[int, int], None]] = None
        self.on_sync_complete_callback: Optional[Callable[[Dict[str, Any]], None]] = None
        self.on_sync_error_callback: Optional[Callable[[str], None]] = None
    
    async def sync(self, full_sync: bool = False) -> Dict[str, Any]:
        """
        Synchronize files from Telegram to local database.
        
        Args:
            full_sync: If True, sync all messages. If False, only sync new messages.
        
        Returns:
            Dictionary with sync statistics.
        """
        if self.is_syncing:
            return {'status': 'already_syncing'}
        
        self.is_syncing = True
        
        if self.on_sync_start_callback:
            self.on_sync_start_callback()
        
        try:
            stats = {
                'total_messages': 0,
                'new_files': 0,
                'updated_files': 0,
                'deleted_files': 0,
                'errors': 0,
                'start_time': datetime.utcnow().isoformat(),
                'end_time': None,
                'duration_seconds': 0
            }
            
            start_time = datetime.utcnow()
            
            # Get last synced message ID
            last_message_id = 0
            if not full_sync and self.last_sync:
                # Get the highest message ID from existing files
                existing_files = self.virtual_file_manager.get_all_files()
                if existing_files:
                    last_message_id = max(f.telegram_message_id for f in existing_files)
            
            # Fetch messages from Telegram
            limit = 100
            offset_id = last_message_id if not full_sync else 0
            
            while True:
                messages = await self.telegram_client.get_messages(
                    limit=limit,
                    offset_id=offset_id
                )
                
                if not messages:
                    break
                
                stats['total_messages'] += len(messages)
                
                if self.on_sync_progress_callback:
                    self.on_sync_progress_callback(stats['total_messages'], 0)
                
                # Process each message
                for message in messages:
                    try:
                        if message.media:
                            file_info = self.telegram_client.get_file_info(message)
                            
                            if file_info and file_info.get('file_size', 0) > 0:
                                # Check if file already exists
                                existing = self.virtual_file_manager.get_file_by_telegram_id(
                                    message.id,
                                    message.chat_id
                                )
                                
                                if existing:
                                    # Update existing file
                                    self._update_existing_file(existing, file_info)
                                    stats['updated_files'] += 1
                                else:
                                    # Add new file
                                    self._add_new_file(message, file_info)
                                    stats['new_files'] += 1
                                
                                offset_id = message.id
                    except Exception as e:
                        print(f"Error processing message {message.id}: {e}")
                        stats['errors'] += 1
                
                if len(messages) < limit:
                    break
            
            # Check for deleted files (optional, can be slow)
            if full_sync:
                deleted_count = await self._check_deleted_files()
                stats['deleted_files'] = deleted_count
            
            end_time = datetime.utcnow()
            stats['end_time'] = end_time.isoformat()
            stats['duration_seconds'] = (end_time - start_time).total_seconds()
            stats['status'] = 'completed'
            
            self.last_sync = end_time
            
            if self.on_sync_complete_callback:
                self.on_sync_complete_callback(stats)
            
            return stats
            
        except Exception as e:
            error_msg = f"Sync error: {str(e)}"
            print(error_msg)
            
            if self.on_sync_error_callback:
                self.on_sync_error_callback(error_msg)
            
            return {
                'status': 'error',
                'error': str(e)
            }
        
        finally:
            self.is_syncing = False
    
    def _add_new_file(self, message, file_info: Dict[str, Any]):
        """Add a new file to database."""
        self.virtual_file_manager.add_file(
            telegram_message_id=message.id,
            telegram_chat_id=message.chat_id,
            file_name=file_info.get('file_name', f"file_{message.id}"),
            file_size=file_info.get('file_size', 0),
            file_type=file_info.get('file_type', ''),
            mime_type=file_info.get('mime_type', '')
        )
    
    def _update_existing_file(self, file: VirtualFile, file_info: Dict[str, Any]):
        """Update an existing file's information."""
        updates = {}
        
        if file_info.get('file_name') and file.file_name != file_info['file_name']:
            updates['file_name'] = file_info['file_name']
        
        if file_info.get('file_size') and file.file_size != file_info['file_size']:
            updates['file_size'] = file_info['file_size']
        
        if updates:
            self.virtual_file_manager.update_file(file.id, **updates)
    
    async def _check_deleted_files(self) -> int:
        """Check for files that were deleted from Telegram."""
        deleted_count = 0
        
        # Get all files from database
        local_files = self.virtual_file_manager.get_all_files()
        
        # Get current message IDs from Telegram
        telegram_message_ids: Set[int] = set()
        
        try:
            messages = await self.telegram_client.get_messages(limit=1000)
            telegram_message_ids = {m.id for m in messages if m.media}
        except Exception as e:
            print(f"Error getting Telegram messages for deletion check: {e}")
            return 0
        
        # Find deleted files
        for file in local_files:
            if file.telegram_message_id not in telegram_message_ids:
                # File was deleted from Telegram
                self.virtual_file_manager.delete_file(file.id)
                deleted_count += 1
        
        return deleted_count
    
    async def sync_single_file(self, message_id: int) -> Optional[VirtualFile]:
        """
        Sync a single file from Telegram.
        
        Args:
            message_id: Telegram message ID
        
        Returns:
            VirtualFile object if successful, None otherwise.
        """
        try:
            messages = await self.telegram_client.get_messages(
                ids=[message_id],
                limit=1
            )
            
            if not messages:
                return None
            
            message = messages[0]
            
            if not message.media:
                return None
            
            file_info = self.telegram_client.get_file_info(message)
            
            # Check if exists
            existing = self.virtual_file_manager.get_file_by_telegram_id(
                message.id,
                message.chat_id
            )
            
            if existing:
                self._update_existing_file(existing, file_info)
                return existing
            else:
                self._add_new_file(message, file_info)
                return self.virtual_file_manager.get_file_by_telegram_id(
                    message.id,
                    message.chat_id
                )
                
        except Exception as e:
            print(f"Error syncing file {message_id}: {e}")
            return None
    
    def get_last_sync(self) -> Optional[datetime]:
        """Get last sync timestamp."""
        return self.last_sync
    
    def get_sync_status(self) -> Dict[str, Any]:
        """Get current sync status."""
        return {
            'is_syncing': self.is_syncing,
            'last_sync': self.last_sync.isoformat() if self.last_sync else None,
            'sync_interval': self.sync_interval,
            'next_sync': None  # Could calculate if auto-sync is enabled
        }
    
    def set_sync_interval(self, interval: int):
        """Set sync interval in seconds."""
        self.sync_interval = interval
    
    async def auto_sync_loop(self):
        """Run automatic sync loop."""
        while True:
            await asyncio.sleep(self.sync_interval)
            
            if not self.is_syncing:
                await self.sync(full_sync=False)
