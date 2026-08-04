"""
Telegram Client wrapper using Telethon.
Handles authentication, file upload/download, and message management.
"""

import asyncio
import os
from pathlib import Path
from typing import Optional, Callable, Dict, Any, List, Union
from datetime import datetime
import hashlib

from telethon import TelegramClient, events
from telethon.tl.types import Message, Document, User, Chat, Channel
from telethon.errors import SessionPasswordNeededError, FloodWaitError, AuthKeyUnregisteredError
from telethon.utils import get_extension


class TelegramClientWrapper:
    """Wrapper class for Telegram client operations."""
    
    # Signals (using simple callable pattern for PyQt compatibility)
    def __init__(self, api_id: int, api_hash: str, session_path: str, config=None):
        """
        Initialize Telegram client wrapper.
        
        Args:
            api_id: Telegram API ID
            api_hash: Telegram API Hash
            session_path: Path to store session file
            config: Optional Config object
        """
        self.api_id = api_id
        self.api_hash = api_hash
        self.session_path = session_path
        self.config = config
        
        self.client: Optional[TelegramClient] = None
        self.is_connected = False
        self.is_authorized = False
        self.current_user: Optional[User] = None
        
        # Callbacks (signals simulation)
        self.connection_status_changed = CallableSignal()
        self.sync_completed = CallableSignal()
        self.on_connect_callback: Optional[Callable] = None
        self.on_disconnect_callback: Optional[Callable] = None
        self.on_new_message_callback: Optional[Callable] = None
        
        # Async loop for background tasks
        self.loop: Optional[asyncio.AbstractEventLoop] = None
        self._running = False


class CallableSignal:
    """Simple signal implementation using callables."""
    
    def __init__(self):
        self._callbacks = []
    
    def connect(self, callback):
        """Connect a callback to this signal."""
        if callback not in self._callbacks:
            self._callbacks.append(callback)
    
    def disconnect(self, callback):
        """Disconnect a callback from this signal."""
        if callback in self._callbacks:
            self._callbacks.remove(callback)
    
    def emit(self, *args, **kwargs):
        """Emit the signal with arguments."""
        for callback in self._callbacks:
            try:
                callback(*args, **kwargs)
            except Exception as e:
                print(f"Signal callback error: {e}")
    
    async def connect(self) -> bool:
        """
        Connect to Telegram.
        
        Returns:
            True if connected successfully, False otherwise.
        """
        try:
            self.client = TelegramClient(
                self.session_path,
                self.api_id,
                self.api_hash
            )
            
            await self.client.connect()
            self.is_connected = True
            self.connection_status_changed.emit(True)
            
            if self.on_connect_callback:
                self.on_connect_callback()
            
            return True
        except Exception as e:
            print(f"Connection error: {e}")
            self.connection_status_changed.emit(False)
            return False
    
    async def disconnect(self):
        """Disconnect from Telegram."""
        try:
            if self.client and self.is_connected:
                await self.client.disconnect()
                self.is_connected = False
                self.is_authorized = False
                self.connection_status_changed.emit(False)
                
                if self.on_disconnect_callback:
                    self.on_disconnect_callback()
        except Exception as e:
            print(f"Disconnect error: {e}")
    
    def start(self):
        """Start the Telegram client in a background thread."""
        import threading
        
        def run_async():
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            self._running = True
            
            async def main():
                await self._start_client()
                # Keep running
                while self._running:
                    await asyncio.sleep(0.1)
            
            self.loop.run_until_complete(main())
        
        thread = threading.Thread(target=run_async, daemon=True)
        thread.start()
    
    async def _start_client(self):
        """Initialize and start the client."""
        await self.connect()
        if self.is_connected:
            authorized = await self.is_user_authorized()
            if authorized:
                self.is_authorized = True
                self.current_user = await self.client.get_me()
                print(f"Logged in as: {self.current_user.first_name}")
            else:
                print("Not authorized - login required")
    
    def stop(self):
        """Stop the client."""
        self._running = False
        if self.loop and self.loop.is_running():
            self.loop.call_soon_threadsafe(self.loop.stop)
    
    async def is_user_authorized(self) -> bool:
        """Check if user is authorized."""
        if not self.client or not self.is_connected:
            return False
        
        try:
            self.is_authorized = await self.client.is_user_authorized()
            if self.is_authorized:
                self.current_user = await self.client.get_me()
            return self.is_authorized
        except AuthKeyUnregisteredError:
            self.is_authorized = False
            return False
        except Exception as e:
            print(f"Authorization check error: {e}")
            return False
    
    async def send_code_request(self, phone_number: str) -> bool:
        """
        Send verification code to phone number.
        
        Args:
            phone_number: Phone number with country code (e.g., '+628123456789')
        
        Returns:
            True if code sent successfully, False otherwise.
        """
        try:
            await self.client.send_code_request(phone_number)
            return True
        except FloodWaitError as e:
            print(f"Flood wait: {e.seconds} seconds")
            raise
        except Exception as e:
            print(f"Send code error: {e}")
            return False
    
    async def sign_in(self, phone_number: str, code: str) -> bool:
        """
        Sign in with phone number and verification code.
        
        Args:
            phone_number: Phone number
            code: Verification code
        
        Returns:
            True if signed in successfully, False otherwise.
        """
        try:
            await self.client.sign_in(phone_number, code)
            self.is_authorized = True
            self.current_user = await self.client.get_me()
            return True
        except SessionPasswordNeededError:
            # 2FA required
            raise
        except Exception as e:
            print(f"Sign in error: {e}")
            return False
    
    async def sign_in_2fa(self, password: str) -> bool:
        """
        Sign in with 2FA password.
        
        Args:
            password: 2FA password
        
        Returns:
            True if signed in successfully, False otherwise.
        """
        try:
            await self.client.sign_in(password=password)
            self.is_authorized = True
            self.current_user = await self.client.get_me()
            return True
        except Exception as e:
            print(f"2FA sign in error: {e}")
            return False
    
    def get_saved_messages_chat(self) -> int:
        """Get the chat ID for Saved Messages."""
        if self.current_user:
            return self.current_user.id
        return 0
    
    async def upload_file(self, file_path: str, caption: str = '',
                          progress_callback: Optional[Callable] = None) -> Optional[Message]:
        """
        Upload file to Saved Messages.
        
        Args:
            file_path: Path to file
            caption: Optional caption
            progress_callback: Callback for progress updates (current, total)
        
        Returns:
            Message object if successful, None otherwise.
        """
        if not self.is_authorized:
            raise Exception("Not authorized")
        
        try:
            chat_id = self.get_saved_messages_chat()
            
            message = await self.client.send_file(
                chat_id,
                file_path,
                caption=caption,
                progress_callback=progress_callback,
                force_document=False
            )
            
            return message
        except Exception as e:
            print(f"Upload error: {e}")
            raise
    
    async def download_file(self, message: Message, download_path: str,
                            progress_callback: Optional[Callable] = None) -> str:
        """
        Download file from Telegram message.
        
        Args:
            message: Telegram message containing file
            download_path: Path to save file
            progress_callback: Callback for progress updates (current, total)
        
        Returns:
            Path to downloaded file
        """
        if not self.is_authorized:
            raise Exception("Not authorized")
        
        try:
            await self.client.download_media(
                message,
                file=download_path,
                progress_callback=progress_callback
            )
            
            return download_path
        except Exception as e:
            print(f"Download error: {e}")
            raise
    
    async def delete_message(self, message_id: int, revoke: bool = True) -> bool:
        """
        Delete a message from Saved Messages.
        
        Args:
            message_id: Message ID to delete
            revoke: Delete for everyone (if applicable)
        
        Returns:
            True if deleted successfully, False otherwise.
        """
        try:
            chat_id = self.get_saved_messages_chat()
            await self.client.delete_messages(chat_id, [message_id], revoke=revoke)
            return True
        except Exception as e:
            print(f"Delete error: {e}")
            return False
    
    async def get_messages(self, limit: int = 100, offset_id: int = 0) -> List[Message]:
        """
        Get messages from Saved Messages.
        
        Args:
            limit: Number of messages to retrieve
            offset_id: Offset message ID
        
        Returns:
            List of Message objects
        """
        try:
            chat_id = self.get_saved_messages_chat()
            messages = await self.client.get_messages(
                chat_id,
                limit=limit,
                min_id=offset_id
            )
            return list(messages) if messages else []
        except Exception as e:
            print(f"Get messages error: {e}")
            return []
    
    async def search_messages(self, query: str, limit: int = 100) -> List[Message]:
        """
        Search messages by text.
        
        Args:
            query: Search query
            limit: Number of messages to retrieve
        
        Returns:
            List of Message objects
        """
        try:
            chat_id = self.get_saved_messages_chat()
            messages = await self.client.get_messages(
                chat_id,
                search=query,
                limit=limit
            )
            return list(messages) if messages else []
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    def get_file_info(self, message: Message) -> Dict[str, Any]:
        """
        Extract file information from a message.
        
        Args:
            message: Telegram message
        
        Returns:
            Dictionary with file information
        """
        if not message.media:
            return {}
        
        media = message.media
        
        info = {
            'message_id': message.id,
            'chat_id': message.chat_id,
            'date': message.date,
            'caption': message.message or '',
            'file_name': '',
            'file_size': 0,
            'file_type': '',
            'mime_type': ''
        }
        
        if hasattr(media, 'document') and isinstance(media.document, Document):
            doc = media.document
            info['file_size'] = doc.size
            
            # Find file name attribute
            for attr in doc.attributes:
                if hasattr(attr, 'file_name'):
                    info['file_name'] = attr.file_name
                    break
            
            # Determine file type
            if doc.mime_type.startswith('image/'):
                info['file_type'] = 'image'
            elif doc.mime_type.startswith('video/'):
                info['file_type'] = 'video'
            elif doc.mime_type.startswith('audio/'):
                info['file_type'] = 'audio'
            elif doc.mime_type == 'application/pdf':
                info['file_type'] = 'pdf'
            else:
                info['file_type'] = 'document'
            
            info['mime_type'] = doc.mime_type
        
        elif hasattr(media, 'photo'):
            info['file_type'] = 'image'
            info['mime_type'] = 'image/jpeg'
            info['file_name'] = f"photo_{message.id}.jpg"
            info['file_size'] = 0  # Photo size not easily available
        
        return info
    
    async def reconnect(self) -> bool:
        """
        Reconnect to Telegram.
        
        Returns:
            True if reconnected successfully, False otherwise.
        """
        try:
            await self.disconnect()
            await asyncio.sleep(1)
            return await self.connect()
        except Exception as e:
            print(f"Reconnect error: {e}")
            return False
    
    def set_on_new_message_callback(self, callback: Callable):
        """Set callback for new messages."""
        self.on_new_message_callback = callback
        
        if self.client:
            @self.client.on(events.NewMessage(chats=[self.get_saved_messages_chat()]))
            async def handler(event):
                if self.on_new_message_callback:
                    self.on_new_message_callback(event.message)
    
    def calculate_file_hash(self, file_path: str) -> str:
        """Calculate SHA-256 hash of a file."""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()


# Global client instance
_telegram_client: Optional[TelegramClientWrapper] = None


def get_telegram_client(api_id: int, api_hash: str, session_path: str) -> TelegramClientWrapper:
    """Get or create Telegram client instance."""
    global _telegram_client
    
    if _telegram_client is None:
        _telegram_client = TelegramClientWrapper(api_id, api_hash, session_path)
    
    return _telegram_client
