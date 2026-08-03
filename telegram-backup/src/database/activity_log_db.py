"""
Activity log database operations for tracking user actions.
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime, timedelta
import json

from database.models import ActivityLog


class ActivityLogManager:
    """Manager class for activity log operations."""
    
    def __init__(self, session: Session):
        self.session = session
    
    def add_log(self, action_type: str, description: str, 
                file_name: Optional[str] = None, status: str = 'info',
                details: Optional[Dict[str, Any]] = None) -> ActivityLog:
        """Add a new activity log entry."""
        details_json = json.dumps(details) if details else None
        
        log = ActivityLog(
            action_type=action_type,
            description=description,
            file_name=file_name,
            status=status,
            details=details_json
        )
        self.session.add(log)
        self.session.commit()
        self.session.refresh(log)
        return log
    
    def get_logs(self, limit: int = 100, offset: int = 0) -> List[ActivityLog]:
        """Get recent activity logs."""
        return self.session.query(ActivityLog).order_by(
            desc(ActivityLog.timestamp)
        ).offset(offset).limit(limit).all()
    
    def get_logs_by_type(self, action_type: str, limit: int = 100) -> List[ActivityLog]:
        """Get logs filtered by action type."""
        return self.session.query(ActivityLog).filter_by(
            action_type=action_type
        ).order_by(desc(ActivityLog.timestamp)).limit(limit).all()
    
    def get_logs_by_status(self, status: str, limit: int = 100) -> List[ActivityLog]:
        """Get logs filtered by status."""
        return self.session.query(ActivityLog).filter_by(
            status=status
        ).order_by(desc(ActivityLog.timestamp)).limit(limit).all()
    
    def get_logs_by_date_range(self, start_date: datetime, end_date: datetime) -> List[ActivityLog]:
        """Get logs within a date range."""
        return self.session.query(ActivityLog).filter(
            ActivityLog.timestamp >= start_date,
            ActivityLog.timestamp <= end_date
        ).order_by(desc(ActivityLog.timestamp)).all()
    
    def get_recent_logs(self, hours: int = 24, limit: int = 100) -> List[ActivityLog]:
        """Get logs from the last N hours."""
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return self.session.query(ActivityLog).filter(
            ActivityLog.timestamp >= cutoff
        ).order_by(desc(ActivityLog.timestamp)).limit(limit).all()
    
    def search_logs(self, query: str, limit: int = 100) -> List[ActivityLog]:
        """Search logs by description or file name."""
        return self.session.query(ActivityLog).filter(
            (ActivityLog.description.ilike(f"%{query}%")) |
            (ActivityLog.file_name.ilike(f"%{query}%"))
        ).order_by(desc(ActivityLog.timestamp)).limit(limit).all()
    
    def clear_logs(self, older_than_days: Optional[int] = None) -> int:
        """Clear logs, optionally only those older than N days."""
        if older_than_days:
            cutoff = datetime.utcnow() - timedelta(days=older_than_days)
            deleted = self.session.query(ActivityLog).filter(
                ActivityLog.timestamp < cutoff
            ).delete()
        else:
            deleted = self.session.query(ActivityLog).delete()
        
        self.session.commit()
        return deleted
    
    def get_log_statistics(self, days: int = 7) -> Dict[str, Any]:
        """Get statistics about activity logs."""
        cutoff = datetime.utcnow() - timedelta(days=days)
        
        # Total logs
        total = self.session.query(ActivityLog).filter(
            ActivityLog.timestamp >= cutoff
        ).count()
        
        # Logs by status
        status_counts = {}
        for status in ['info', 'success', 'warning', 'error']:
            count = self.session.query(ActivityLog).filter(
                ActivityLog.status == status,
                ActivityLog.timestamp >= cutoff
            ).count()
            status_counts[status] = count
        
        # Logs by action type
        action_counts = {}
        actions = self.session.query(
            ActivityLog.action_type,
            self.session.query(ActivityLog).filter(
                ActivityLog.timestamp >= cutoff
            ).count()
        ).group_by(ActivityLog.action_type).all()
        
        for action, count in actions:
            action_counts[action] = count
        
        return {
            'total': total,
            'by_status': status_counts,
            'by_action': action_counts,
            'period_days': days
        }
    
    def log_to_dict(self, log: ActivityLog) -> Dict[str, Any]:
        """Convert log entry to dictionary."""
        return {
            'id': log.id,
            'action_type': log.action_type,
            'description': log.description,
            'file_name': log.file_name,
            'status': log.status,
            'timestamp': log.timestamp.isoformat() if log.timestamp else None,
            'details': json.loads(log.details) if log.details else None
        }
    
    def get_error_logs(self, limit: int = 50) -> List[ActivityLog]:
        """Get recent error logs."""
        return self.get_logs_by_status('error', limit)
    
    def log_upload(self, file_name: str, status: str = 'success', 
                   details: Optional[Dict[str, Any]] = None):
        """Convenience method for logging upload actions."""
        return self.add_log(
            action_type='upload',
            description=f"File uploaded: {file_name}",
            file_name=file_name,
            status=status,
            details=details
        )
    
    def log_download(self, file_name: str, status: str = 'success',
                     details: Optional[Dict[str, Any]] = None):
        """Convenience method for logging download actions."""
        return self.add_log(
            action_type='download',
            description=f"File downloaded: {file_name}",
            file_name=file_name,
            status=status,
            details=details
        )
    
    def log_delete(self, file_name: str, status: str = 'success',
                   details: Optional[Dict[str, Any]] = None):
        """Convenience method for logging delete actions."""
        return self.add_log(
            action_type='delete',
            description=f"File deleted: {file_name}",
            file_name=file_name,
            status=status,
            details=details
        )
    
    def log_rename(self, old_name: str, new_name: str,
                   details: Optional[Dict[str, Any]] = None):
        """Convenience method for logging rename actions."""
        return self.add_log(
            action_type='rename',
            description=f"File renamed from '{old_name}' to '{new_name}'",
            file_name=new_name,
            status='info',
            details=details
        )
    
    def log_login(self, status: str = 'success',
                  details: Optional[Dict[str, Any]] = None):
        """Convenience method for logging login actions."""
        return self.add_log(
            action_type='login',
            description="User logged in successfully" if status == 'success' else "Login failed",
            status=status,
            details=details
        )
    
    def log_error(self, description: str, file_name: Optional[str] = None,
                  details: Optional[Dict[str, Any]] = None):
        """Convenience method for logging errors."""
        return self.add_log(
            action_type='error',
            description=description,
            file_name=file_name,
            status='error',
            details=details
        )
