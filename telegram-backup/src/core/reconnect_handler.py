"""
Reconnect handler for automatic reconnection to Telegram.
"""

import asyncio
from typing import Optional, Callable, Dict, Any
from datetime import datetime, timedelta
from enum import Enum


class ConnectionState(Enum):
    CONNECTED = 'connected'
    DISCONNECTED = 'disconnected'
    RECONNECTING = 'reconnecting'
    FAILED = 'failed'


class ReconnectHandler:
    """Handles automatic reconnection to Telegram."""
    
    def __init__(self, telegram_client, max_retries: int = 10, 
                 base_delay: float = 1.0, max_delay: float = 60.0):
        """
        Initialize reconnect handler.
        
        Args:
            telegram_client: Telegram client wrapper instance
            max_retries: Maximum number of retry attempts
            base_delay: Base delay in seconds for exponential backoff
            max_delay: Maximum delay in seconds between retries
        """
        self.telegram_client = telegram_client
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        
        self.retry_count = 0
        self.last_attempt: Optional[datetime] = None
        self.next_attempt: Optional[datetime] = None
        self.state = ConnectionState.DISCONNECTED
        
        # Callbacks
        self.on_state_change_callback: Optional[Callable[[ConnectionState], None]] = None
        self.on_reconnect_success_callback: Optional[Callable] = None
        self.on_reconnect_failure_callback: Optional[Callable] = None
    
    def calculate_delay(self) -> float:
        """
        Calculate delay using exponential backoff with jitter.
        
        Returns:
            Delay in seconds.
        """
        import random
        
        # Exponential backoff
        delay = min(self.base_delay * (2 ** self.retry_count), self.max_delay)
        
        # Add jitter (±25%)
        jitter = delay * 0.25 * (random.random() - 0.5)
        delay += jitter
        
        return max(delay, 0.1)  # Minimum 0.1 seconds
    
    async def attempt_reconnect(self) -> bool:
        """
        Attempt to reconnect to Telegram.
        
        Returns:
            True if reconnected successfully, False otherwise.
        """
        self.last_attempt = datetime.utcnow()
        self.state = ConnectionState.RECONNECTING
        
        if self.on_state_change_callback:
            self.on_state_change_callback(self.state)
        
        try:
            success = await self.telegram_client.reconnect()
            
            if success:
                # Check if actually authorized
                is_authorized = await self.telegram_client.is_user_authorized()
                
                if is_authorized:
                    self.retry_count = 0
                    self.state = ConnectionState.CONNECTED
                    
                    if self.on_state_change_callback:
                        self.on_state_change_callback(self.state)
                    
                    if self.on_reconnect_success_callback:
                        self.on_reconnect_success_callback()
                    
                    return True
            
            # Reconnection failed
            self.retry_count += 1
            
            if self.retry_count >= self.max_retries:
                self.state = ConnectionState.FAILED
                
                if self.on_state_change_callback:
                    self.on_state_change_callback(self.state)
                
                if self.on_reconnect_failure_callback:
                    self.on_reconnect_failure_callback()
                
                return False
            
            # Schedule next attempt
            delay = self.calculate_delay()
            self.next_attempt = self.last_attempt + timedelta(seconds=delay)
            
            return False
            
        except Exception as e:
            print(f"Reconnect attempt failed: {e}")
            self.retry_count += 1
            
            if self.retry_count >= self.max_retries:
                self.state = ConnectionState.FAILED
                
                if self.on_state_change_callback:
                    self.on_state_change_callback(self.state)
                
                if self.on_reconnect_failure_callback:
                    self.on_reconnect_failure_callback()
            
            return False
    
    async def reconnect_with_retry(self) -> bool:
        """
        Continuously attempt to reconnect until success or max retries.
        
        Returns:
            True if reconnected successfully, False if max retries exceeded.
        """
        while self.retry_count < self.max_retries:
            if await self.attempt_reconnect():
                return True
            
            # Wait before next attempt
            if self.next_attempt:
                delay = (self.next_attempt - datetime.utcnow()).total_seconds()
                if delay > 0:
                    await asyncio.sleep(delay)
        
        return False
    
    def reset(self):
        """Reset reconnect handler state."""
        self.retry_count = 0
        self.last_attempt = None
        self.next_attempt = None
        self.state = ConnectionState.DISCONNECTED
    
    def get_status(self) -> Dict[str, Any]:
        """Get current reconnect status."""
        return {
            'state': self.state.value,
            'retry_count': self.retry_count,
            'max_retries': self.max_retries,
            'last_attempt': self.last_attempt.isoformat() if self.last_attempt else None,
            'next_attempt': self.next_attempt.isoformat() if self.next_attempt else None,
            'can_retry': self.retry_count < self.max_retries
        }
    
    def set_max_retries(self, max_retries: int):
        """Set maximum number of retries."""
        self.max_retries = max_retries
    
    def is_connected(self) -> bool:
        """Check if currently connected."""
        return self.state == ConnectionState.CONNECTED
    
    def is_reconnecting(self) -> bool:
        """Check if currently reconnecting."""
        return self.state == ConnectionState.RECONNECTING
    
    def has_failed(self) -> bool:
        """Check if reconnect has failed permanently."""
        return self.state == ConnectionState.FAILED


class ConnectionMonitor:
    """Monitors connection status and triggers reconnect when needed."""
    
    def __init__(self, reconnect_handler: ReconnectHandler, check_interval: float = 30.0):
        """
        Initialize connection monitor.
        
        Args:
            reconnect_handler: Reconnect handler instance
            check_interval: Interval in seconds to check connection
        """
        self.reconnect_handler = reconnect_handler
        self.check_interval = check_interval
        self.is_running = False
        self._monitor_task: Optional[asyncio.Task] = None
    
    async def start(self):
        """Start monitoring connection."""
        if self.is_running:
            return
        
        self.is_running = True
        self._monitor_task = asyncio.create_task(self._monitor_loop())
    
    async def stop(self):
        """Stop monitoring connection."""
        self.is_running = False
        
        if self._monitor_task:
            self._monitor_task.cancel()
            try:
                await self._monitor_task
            except asyncio.CancelledError:
                pass
            
            self._monitor_task = None
    
    async def _monitor_loop(self):
        """Main monitoring loop."""
        while self.is_running:
            try:
                await asyncio.sleep(self.check_interval)
                
                # Check if connection is lost
                if not self.reconnect_handler.is_connected():
                    # Check if client is actually disconnected
                    if not self.reconnect_handler.telegram_client.is_connected:
                        # Trigger reconnect
                        asyncio.create_task(self.reconnect_handler.reconnect_with_retry())
                        
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Monitor error: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get monitor status."""
        return {
            'is_running': self.is_running,
            'check_interval': self.check_interval,
            'connection_status': self.reconnect_handler.get_status()
        }
