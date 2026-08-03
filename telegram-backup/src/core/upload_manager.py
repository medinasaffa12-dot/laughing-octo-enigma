"""
Upload manager with queue system for handling file uploads.
"""

import asyncio
from pathlib import Path
from typing import Optional, Callable, Dict, Any, List
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
import os

from sqlalchemy.orm import Session


class UploadStatus(Enum):
    PENDING = 'pending'
    UPLOADING = 'uploading'
    PAUSED = 'paused'
    COMPLETED = 'completed'
    FAILED = 'failed'
    CANCELLED = 'cancelled'


@dataclass
class UploadTask:
    """Represents an upload task."""
    id: int
    file_path: str
    file_name: str
    file_size: int
    folder_id: Optional[int] = None
    status: UploadStatus = UploadStatus.PENDING
    progress: int = 0
    bytes_uploaded: int = 0
    speed: int = 0  # bytes per second
    eta: Optional[int] = None  # seconds
    retry_count: int = 0
    max_retries: int = 3
    error_message: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    telegram_message_id: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'file_path': self.file_path,
            'file_name': self.file_name,
            'file_size': self.file_size,
            'folder_id': self.folder_id,
            'status': self.status.value,
            'progress': self.progress,
            'bytes_uploaded': self.bytes_uploaded,
            'speed': self.speed,
            'eta': self.eta,
            'retry_count': self.retry_count,
            'error_message': self.error_message
        }


class UploadManager:
    """Manages upload queue and operations."""
    
    def __init__(self, session: Session, max_concurrent: int = 3):
        self.session = session
        self.max_concurrent = max_concurrent
        self.queue: List[UploadTask] = []
        self.active_tasks: Dict[int, UploadTask] = {}
        self.task_counter = 0
        self.is_running = False
        self._pause_event = asyncio.Event()
        self._pause_event.set()
        
        # Callbacks
        self.on_progress_callback: Optional[Callable[[int, Dict], None]] = None
        self.on_complete_callback: Optional[Callable[[int, Dict], None]] = None
        self.on_error_callback: Optional[Callable[[int, str], None]] = None
    
    def add_task(self, file_path: str, folder_id: Optional[int] = None) -> int:
        """Add a file to upload queue."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        self.task_counter += 1
        task = UploadTask(
            id=self.task_counter,
            file_path=str(path.absolute()),
            file_name=path.name,
            file_size=path.stat().st_size,
            folder_id=folder_id
        )
        self.queue.append(task)
        return task.id
    
    def add_folder(self, folder_path: str, parent_folder_id: Optional[int] = None) -> List[int]:
        """Add all files in a folder recursively."""
        path = Path(folder_path)
        if not path.is_dir():
            raise NotADirectoryError(f"Not a directory: {folder_path}")
        
        task_ids = []
        for file_path in path.rglob('*'):
            if file_path.is_file():
                try:
                    task_id = self.add_task(str(file_path), parent_folder_id)
                    task_ids.append(task_id)
                except Exception as e:
                    print(f"Error adding {file_path}: {e}")
        
        return task_ids
    
    def remove_task(self, task_id: int) -> bool:
        """Remove a task from queue."""
        for i, task in enumerate(self.queue):
            if task.id == task_id:
                if task.status in [UploadStatus.UPLOADING, UploadStatus.PAUSED]:
                    self.cancel_task(task_id)
                self.queue.pop(i)
                return True
        return False
    
    def pause_task(self, task_id: int) -> bool:
        """Pause a specific task."""
        for task in self.queue + list(self.active_tasks.values()):
            if task.id == task_id and task.status == UploadStatus.UPLOADING:
                task.status = UploadStatus.PAUSED
                return True
        return False
    
    def resume_task(self, task_id: int) -> bool:
        """Resume a paused task."""
        for task in self.queue:
            if task.id == task_id and task.status == UploadStatus.PAUSED:
                task.status = UploadStatus.PENDING
                return True
        return False
    
    def cancel_task(self, task_id: int) -> bool:
        """Cancel a task."""
        for task in self.queue + list(self.active_tasks.values()):
            if task.id == task_id:
                task.status = UploadStatus.CANCELLED
                task.error_message = "Cancelled by user"
                return True
        return False
    
    def pause_all(self):
        """Pause all tasks."""
        self._pause_event.clear()
        for task in self.queue + list(self.active_tasks.values()):
            if task.status == UploadStatus.UPLOADING:
                task.status = UploadStatus.PAUSED
    
    def resume_all(self):
        """Resume all paused tasks."""
        self._pause_event.set()
        for task in self.queue:
            if task.status == UploadStatus.PAUSED:
                task.status = UploadStatus.PENDING
    
    def cancel_all(self):
        """Cancel all tasks."""
        for task in self.queue + list(self.active_tasks.values()):
            task.status = UploadStatus.CANCELLED
            task.error_message = "Cancelled by user"
    
    def get_queue_status(self) -> Dict[str, Any]:
        """Get current queue status."""
        pending = sum(1 for t in self.queue if t.status == UploadStatus.PENDING)
        uploading = len(self.active_tasks)
        paused = sum(1 for t in self.queue if t.status == UploadStatus.PAUSED)
        completed = sum(1 for t in self.queue if t.status == UploadStatus.COMPLETED)
        failed = sum(1 for t in self.queue if t.status == UploadStatus.FAILED)
        
        return {
            'pending': pending,
            'uploading': uploading,
            'paused': paused,
            'completed': completed,
            'failed': failed,
            'total': len(self.queue) + len(self.active_tasks)
        }
    
    def get_task(self, task_id: int) -> Optional[UploadTask]:
        """Get task by ID."""
        for task in self.queue + list(self.active_tasks.values()):
            if task.id == task_id:
                return task
        return None
    
    def get_all_tasks(self) -> List[UploadTask]:
        """Get all tasks."""
        return self.queue + list(self.active_tasks.values())
    
    async def run(self, telegram_client):
        """Run the upload manager."""
        self.is_running = True
        
        while self.is_running:
            await self._pause_event.wait()
            
            # Check if we can start more tasks
            while len(self.active_tasks) < self.max_concurrent and self.queue:
                # Find next pending task
                next_task = None
                for task in self.queue:
                    if task.status == UploadStatus.PENDING:
                        next_task = task
                        break
                
                if not next_task:
                    break
                
                # Start the task
                self.queue.remove(next_task)
                self.active_tasks[next_task.id] = next_task
                asyncio.create_task(self._execute_upload(next_task, telegram_client))
            
            # Check if all tasks are done
            if not self.queue and not self.active_tasks:
                self.is_running = False
                break
            
            await asyncio.sleep(0.5)
    
    async def _execute_upload(self, task: UploadTask, telegram_client):
        """Execute a single upload task."""
        task.status = UploadStatus.UPLOADING
        task.started_at = datetime.utcnow()
        
        last_update = datetime.utcnow()
        last_bytes = 0
        
        def progress_callback(current, total):
            nonlocal last_update, last_bytes
            
            task.bytes_uploaded = current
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
            # Upload file
            message = await telegram_client.upload_file(
                task.file_path,
                caption=task.file_name,
                progress_callback=progress_callback
            )
            
            task.telegram_message_id = message.id
            task.status = UploadStatus.COMPLETED
            task.completed_at = datetime.utcnow()
            
            if self.on_complete_callback:
                self.on_complete_callback(task.id, task.to_dict())
                
        except Exception as e:
            task.error_message = str(e)
            task.retry_count += 1
            
            if task.retry_count < task.max_retries:
                # Retry
                task.status = UploadStatus.PENDING
                task.progress = 0
                task.bytes_uploaded = 0
                task.speed = 0
                task.eta = None
                self.queue.append(task)
            else:
                task.status = UploadStatus.FAILED
                
                if self.on_error_callback:
                    self.on_error_callback(task.id, str(e))
        
        finally:
            if task.id in self.active_tasks:
                del self.active_tasks[task.id]
    
    def stop(self):
        """Stop the upload manager."""
        self.is_running = False
        self.cancel_all()
