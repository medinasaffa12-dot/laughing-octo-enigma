"""
Download manager with queue system for handling file downloads.
"""

import asyncio
from pathlib import Path
from typing import Optional, Callable, Dict, Any, List
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum

from sqlalchemy.orm import Session


class DownloadStatus(Enum):
    PENDING = 'pending'
    DOWNLOADING = 'downloading'
    PAUSED = 'paused'
    COMPLETED = 'completed'
    FAILED = 'failed'
    CANCELLED = 'cancelled'


@dataclass
class DownloadTask:
    """Represents a download task."""
    id: int
    virtual_file_id: int
    telegram_message_id: int
    telegram_chat_id: int
    file_name: str
    file_size: int
    destination_path: str
    status: DownloadStatus = DownloadStatus.PENDING
    progress: int = 0
    bytes_downloaded: int = 0
    speed: int = 0  # bytes per second
    eta: Optional[int] = None  # seconds
    retry_count: int = 0
    max_retries: int = 3
    error_message: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'virtual_file_id': self.virtual_file_id,
            'telegram_message_id': self.telegram_message_id,
            'file_name': self.file_name,
            'file_size': self.file_size,
            'destination_path': self.destination_path,
            'status': self.status.value,
            'progress': self.progress,
            'bytes_downloaded': self.bytes_downloaded,
            'speed': self.speed,
            'eta': self.eta,
            'retry_count': self.retry_count,
            'error_message': self.error_message
        }


class DownloadManager:
    """Manages download queue and operations."""
    
    def __init__(self, session: Session, max_concurrent: int = 3):
        self.session = session
        self.max_concurrent = max_concurrent
        self.queue: List[DownloadTask] = []
        self.active_tasks: Dict[int, DownloadTask] = {}
        self.task_counter = 0
        self.is_running = False
        self._pause_event = asyncio.Event()
        self._pause_event.set()
        
        # Callbacks
        self.on_progress_callback: Optional[Callable[[int, Dict], None]] = None
        self.on_complete_callback: Optional[Callable[[int, Dict], None]] = None
        self.on_error_callback: Optional[Callable[[int, str], None]] = None
    
    def add_task(self, virtual_file_id: int, telegram_message_id: int,
                 telegram_chat_id: int, file_name: str, file_size: int,
                 destination_path: str) -> int:
        """Add a file to download queue."""
        self.task_counter += 1
        task = DownloadTask(
            id=self.task_counter,
            virtual_file_id=virtual_file_id,
            telegram_message_id=telegram_message_id,
            telegram_chat_id=telegram_chat_id,
            file_name=file_name,
            file_size=file_size,
            destination_path=destination_path
        )
        self.queue.append(task)
        return task.id
    
    def add_multiple(self, files: List[Dict[str, Any]], default_destination: str) -> List[int]:
        """Add multiple files to download queue."""
        task_ids = []
        for file_info in files:
            try:
                dest = file_info.get('destination', default_destination)
                task_id = self.add_task(
                    virtual_file_id=file_info['virtual_file_id'],
                    telegram_message_id=file_info['telegram_message_id'],
                    telegram_chat_id=file_info['telegram_chat_id'],
                    file_name=file_info['file_name'],
                    file_size=file_info['file_size'],
                    destination_path=dest
                )
                task_ids.append(task_id)
            except Exception as e:
                print(f"Error adding download task: {e}")
        return task_ids
    
    def remove_task(self, task_id: int) -> bool:
        """Remove a task from queue."""
        for i, task in enumerate(self.queue):
            if task.id == task_id:
                if task.status in [DownloadStatus.DOWNLOADING, DownloadStatus.PAUSED]:
                    self.cancel_task(task_id)
                self.queue.pop(i)
                return True
        return False
    
    def pause_task(self, task_id: int) -> bool:
        """Pause a specific task."""
        for task in self.queue + list(self.active_tasks.values()):
            if task.id == task_id and task.status == DownloadStatus.DOWNLOADING:
                task.status = DownloadStatus.PAUSED
                return True
        return False
    
    def resume_task(self, task_id: int) -> bool:
        """Resume a paused task."""
        for task in self.queue:
            if task.id == task_id and task.status == DownloadStatus.PAUSED:
                task.status = DownloadStatus.PENDING
                return True
        return False
    
    def cancel_task(self, task_id: int) -> bool:
        """Cancel a task."""
        for task in self.queue + list(self.active_tasks.values()):
            if task.id == task_id:
                task.status = DownloadStatus.CANCELLED
                task.error_message = "Cancelled by user"
                return True
        return False
    
    def pause_all(self):
        """Pause all tasks."""
        self._pause_event.clear()
        for task in self.queue + list(self.active_tasks.values()):
            if task.status == DownloadStatus.DOWNLOADING:
                task.status = DownloadStatus.PAUSED
    
    def resume_all(self):
        """Resume all paused tasks."""
        self._pause_event.set()
        for task in self.queue:
            if task.status == DownloadStatus.PAUSED:
                task.status = DownloadStatus.PENDING
    
    def cancel_all(self):
        """Cancel all tasks."""
        for task in self.queue + list(self.active_tasks.values()):
            task.status = DownloadStatus.CANCELLED
            task.error_message = "Cancelled by user"
    
    def get_queue_status(self) -> Dict[str, Any]:
        """Get current queue status."""
        pending = sum(1 for t in self.queue if t.status == DownloadStatus.PENDING)
        downloading = len(self.active_tasks)
        paused = sum(1 for t in self.queue if t.status == DownloadStatus.PAUSED)
        completed = sum(1 for t in self.queue if t.status == DownloadStatus.COMPLETED)
        failed = sum(1 for t in self.queue if t.status == DownloadStatus.FAILED)
        
        return {
            'pending': pending,
            'downloading': downloading,
            'paused': paused,
            'completed': completed,
            'failed': failed,
            'total': len(self.queue) + len(self.active_tasks)
        }
    
    def get_task(self, task_id: int) -> Optional[DownloadTask]:
        """Get task by ID."""
        for task in self.queue + list(self.active_tasks.values()):
            if task.id == task_id:
                return task
        return None
    
    def get_all_tasks(self) -> List[DownloadTask]:
        """Get all tasks."""
        return self.queue + list(self.active_tasks.values())
    
    async def run(self, telegram_client):
        """Run the download manager."""
        self.is_running = True
        
        while self.is_running:
            await self._pause_event.wait()
            
            # Check if we can start more tasks
            while len(self.active_tasks) < self.max_concurrent and self.queue:
                # Find next pending task
                next_task = None
                for task in self.queue:
                    if task.status == DownloadStatus.PENDING:
                        next_task = task
                        break
                
                if not next_task:
                    break
                
                # Start the task
                self.queue.remove(next_task)
                self.active_tasks[next_task.id] = next_task
                asyncio.create_task(self._execute_download(next_task, telegram_client))
            
            # Check if all tasks are done
            if not self.queue and not self.active_tasks:
                self.is_running = False
                break
            
            await asyncio.sleep(0.5)
    
    async def _execute_download(self, task: DownloadTask, telegram_client):
        """Execute a single download task."""
        task.status = DownloadStatus.DOWNLOADING
        task.started_at = datetime.utcnow()
        
        # Ensure destination directory exists
        dest_path = Path(task.destination_path)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        
        last_update = datetime.utcnow()
        last_bytes = 0
        
        def progress_callback(current, total):
            nonlocal last_update, last_bytes
            
            task.bytes_downloaded = current
            task.progress = int((current / total) * 100) if total > 0 else 0
            
            # Calculate speed and ETA
            now = datetime.utcnow()
            time_diff = (now - last_update).total_seconds()
            if time_diff > 0:
                bytes_diff = current - last_bytes
                task.speed = int(bytes_diff / time_diff)
                
                remaining = total - current
                if task.speed > 0:
                    task.eta = int(remaining / task.speed)
            
            last_update = now
            last_bytes = current
            
            if self.on_progress_callback:
                self.on_progress_callback(task.id, task.to_dict())
        
        try:
            # Create a mock message object for download
            from telethon.tl.types import Message
            message = Message(
                id=task.telegram_message_id,
                chat_id=task.telegram_chat_id
            )
            
            # Download file
            await telegram_client.download_file(
                message,
                task.destination_path,
                progress_callback=progress_callback
            )
            
            task.status = DownloadStatus.COMPLETED
            task.completed_at = datetime.utcnow()
            
            if self.on_complete_callback:
                self.on_complete_callback(task.id, task.to_dict())
                
        except Exception as e:
            task.error_message = str(e)
            task.retry_count += 1
            
            if task.retry_count < task.max_retries:
                # Retry
                task.status = DownloadStatus.PENDING
                task.progress = 0
                task.bytes_downloaded = 0
                task.speed = 0
                task.eta = None
                self.queue.append(task)
            else:
                task.status = DownloadStatus.FAILED
                
                if self.on_error_callback:
                    self.on_error_callback(task.id, str(e))
        
        finally:
            if task.id in self.active_tasks:
                del self.active_tasks[task.id]
    
    def stop(self):
        """Stop the download manager."""
        self.is_running = False
        self.cancel_all()
