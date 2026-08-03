"""
Database models for Telegram Backup application.
Uses SQLAlchemy for ORM with SQLite backend.
"""

from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, ForeignKey, BigInteger, Text
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from typing import Optional

Base = declarative_base()


class VirtualFolder(Base):
    """Virtual folder model for organizing files."""
    __tablename__ = 'virtual_folders'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    parent_id = Column(Integer, ForeignKey('virtual_folders.id'), nullable=True)
    path = Column(String(1024), nullable=False, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    children = relationship('VirtualFolder', backref='parent', remote_side=[id])
    files = relationship('VirtualFile', back_populates='folder', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<VirtualFolder(id={self.id}, name='{self.name}', path='{self.path}')>"


class VirtualFile(Base):
    """Virtual file model mapping to Telegram messages."""
    __tablename__ = 'virtual_files'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    telegram_message_id = Column(Integer, nullable=False)
    telegram_chat_id = Column(BigInteger, nullable=False)
    file_name = Column(String(512), nullable=False)
    file_size = Column(BigInteger, nullable=False)
    file_type = Column(String(100))  # image, video, document, audio, etc.
    mime_type = Column(String(256))
    folder_id = Column(Integer, ForeignKey('virtual_folders.id'), nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    downloaded_at = Column(DateTime, nullable=True)
    is_favorite = Column(Boolean, default=False)
    file_hash = Column(String(64), nullable=True)  # SHA-256 hash
    thumbnail_path = Column(String(512), nullable=True)
    
    # Relationship
    folder = relationship('VirtualFolder', back_populates='files')
    
    def __repr__(self):
        return f"<VirtualFile(id={self.id}, name='{self.file_name}', size={self.file_size})>"


class ActivityLog(Base):
    """Activity log model for tracking user actions."""
    __tablename__ = 'activity_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    action_type = Column(String(50), nullable=False)  # upload, download, delete, rename, etc.
    description = Column(Text, nullable=False)
    file_name = Column(String(512), nullable=True)
    status = Column(String(20), default='info')  # info, success, warning, error
    timestamp = Column(DateTime, default=datetime.utcnow)
    details = Column(Text, nullable=True)  # JSON string for additional details
    
    def __repr__(self):
        return f"<ActivityLog(id={self.id}, action='{self.action_type}', status='{self.status}')>"


class Settings(Base):
    """Application settings model."""
    __tablename__ = 'settings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(100), nullable=False, unique=True)
    value = Column(Text, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Settings(key='{self.key}', value='{self.value}')>"


class DownloadQueue(Base):
    """Download queue model for managing downloads."""
    __tablename__ = 'download_queue'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    virtual_file_id = Column(Integer, ForeignKey('virtual_files.id'), nullable=False)
    destination_path = Column(String(1024), nullable=False)
    status = Column(String(20), default='pending')  # pending, downloading, paused, completed, failed, cancelled
    progress = Column(Integer, default=0)  # Percentage 0-100
    bytes_downloaded = Column(BigInteger, default=0)
    speed = Column(BigInteger, default=0)  # Bytes per second
    eta = Column(Integer, nullable=True)  # Estimated time in seconds
    retry_count = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationship
    virtual_file = relationship('VirtualFile')
    
    def __repr__(self):
        return f"<DownloadQueue(id={self.id}, status='{self.status}', progress={self.progress}%)>"


class UploadQueue(Base):
    """Upload queue model for managing uploads."""
    __tablename__ = 'upload_queue'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    file_path = Column(String(1024), nullable=False)
    file_name = Column(String(512), nullable=False)
    file_size = Column(BigInteger, nullable=False)
    folder_id = Column(Integer, ForeignKey('virtual_folders.id'), nullable=True)
    status = Column(String(20), default='pending')  # pending, uploading, paused, completed, failed, cancelled
    progress = Column(Integer, default=0)  # Percentage 0-100
    bytes_uploaded = Column(BigInteger, default=0)
    speed = Column(BigInteger, default=0)  # Bytes per second
    eta = Column(Integer, nullable=True)  # Estimated time in seconds
    retry_count = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    telegram_message_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationship
    folder = relationship('VirtualFolder')
    
    def __repr__(self):
        return f"<UploadQueue(id={self.id}, status='{self.status}', progress={self.progress}%)>"


# Database initialization
def init_database(db_path: str):
    """Initialize the database and create tables."""
    engine = create_engine(f'sqlite:///{db_path}', echo=False)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return Session()


def get_session(db_path: str):
    """Get a database session."""
    engine = create_engine(f'sqlite:///{db_path}', echo=False)
    Session = sessionmaker(bind=engine)
    return Session()
