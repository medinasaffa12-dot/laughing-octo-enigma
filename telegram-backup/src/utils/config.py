"""
Configuration management for Telegram Backup application.
Handles loading, saving, and validating configuration settings.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime


class Config:
    """Configuration manager for the application."""
    
    DEFAULT_CONFIG = {
        'api_id': '',
        'api_hash': '',
        'theme': 'dark',
        'language': 'id',
        'download_folder': '',
        'auto_login': True,
        'max_retry': 10,
        'chunk_size': 524288,  # 512KB
        'window_geometry': None,
        'window_state': None,
        'column_widths': {},
        'last_sync': None,
        'notifications_enabled': True,
        'sound_enabled': False,
        'auto_sync': True,
        'sync_interval': 300,  # seconds
    }
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration manager.
        
        Args:
            config_path: Path to configuration file. If None, uses default location.
        """
        if config_path:
            self.config_path = Path(config_path)
        else:
            # Use same directory as executable for portable mode
            if getattr(os, 'frozen', False):
                # Running as compiled executable
                self.config_path = Path(os.path.dirname(os.executable)) / 'config.json'
            else:
                # Running as script
                self.config_path = Path(__file__).parent.parent.parent / 'config.json'
        
        self.config = self.DEFAULT_CONFIG.copy()
        self.load()
    
    def load(self) -> bool:
        """
        Load configuration from file.
        
        Returns:
            True if loaded successfully, False otherwise.
        """
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                
                # Merge with defaults to ensure all keys exist
                for key, value in loaded_config.items():
                    if key in self.config:
                        self.config[key] = value
                
                return True
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading config: {e}")
        
        return False
    
    def save(self) -> bool:
        """
        Save configuration to file.
        
        Returns:
            True if saved successfully, False otherwise.
        """
        try:
            # Ensure directory exists
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            
            return True
        except IOError as e:
            print(f"Error saving config: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value.
        
        Args:
            key: Configuration key.
            default: Default value if key doesn't exist.
        
        Returns:
            Configuration value or default.
        """
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any, save: bool = True) -> bool:
        """
        Set configuration value.
        
        Args:
            key: Configuration key.
            value: Configuration value.
            save: Whether to save immediately.
        
        Returns:
            True if saved successfully (if save=True), False otherwise.
        """
        self.config[key] = value
        
        if save:
            return self.save()
        
        return True
    
    def update(self, values: Dict[str, Any], save: bool = True) -> bool:
        """
        Update multiple configuration values.
        
        Args:
            values: Dictionary of key-value pairs to update.
            save: Whether to save immediately.
        
        Returns:
            True if saved successfully (if save=True), False otherwise.
        """
        for key, value in values.items():
            self.config[key] = value
        
        if save:
            return self.save()
        
        return True
    
    def delete(self, key: str, save: bool = True) -> bool:
        """
        Delete configuration key.
        
        Args:
            key: Configuration key to delete.
            save: Whether to save immediately.
        
        Returns:
            True if saved successfully (if save=True), False otherwise.
        """
        if key in self.config:
            del self.config[key]
            
            if save:
                return self.save()
        
        return True
    
    def reset(self, save: bool = True) -> bool:
        """
        Reset configuration to defaults.
        
        Args:
            save: Whether to save immediately.
        
        Returns:
            True if saved successfully (if save=True), False otherwise.
        """
        self.config = self.DEFAULT_CONFIG.copy()
        
        if save:
            return self.save()
        
        return True
    
    def is_valid(self) -> bool:
        """
        Check if configuration is valid.
        
        Returns:
            True if API credentials are set, False otherwise.
        """
        return bool(self.config.get('api_id') and self.config.get('api_hash'))
    
    def has_credentials(self) -> bool:
        """
        Check if Telegram API credentials are configured.
        
        Returns:
            True if credentials are set, False otherwise.
        """
        api_id = self.config.get('api_id', '')
        api_hash = self.config.get('api_hash', '')
        return bool(api_id and api_hash)
    
    def get_api_credentials(self) -> tuple:
        """
        Get Telegram API credentials.
        
        Returns:
            Tuple of (api_id, api_hash).
        """
        return (
            int(self.config.get('api_id', 0)),
            self.config.get('api_hash', '')
        )
    
    def get_theme(self) -> str:
        """
        Get current theme.
        
        Returns:
            Theme name ('dark' or 'light').
        """
        return self.config.get('theme', 'dark')
    
    def set_theme(self, theme: str) -> bool:
        """
        Set theme.
        
        Args:
            theme: Theme name ('dark' or 'light').
        
        Returns:
            True if saved successfully, False otherwise.
        """
        if theme not in ['dark', 'light']:
            return False
        
        return self.set('theme', theme)
    
    def get_download_folder(self) -> str:
        """
        Get default download folder.
        
        Returns:
            Path to download folder.
        """
        folder = self.config.get('download_folder', '')
        
        if not folder:
            # Default to user's Downloads folder
            folder = str(Path.home() / 'Downloads' / 'Telegram Backup')
        
        return folder
    
    def ensure_download_folder_exists(self) -> str:
        """
        Ensure download folder exists.
        
        Returns:
            Path to download folder.
        """
        folder = self.get_download_folder()
        Path(folder).mkdir(parents=True, exist_ok=True)
        return folder
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Get configuration as dictionary.
        
        Returns:
            Configuration dictionary.
        """
        return self.config.copy()
    
    def get_all(self) -> Dict[str, Any]:
        """
        Get all configuration values as dictionary.
        Alias for to_dict() for compatibility.
        
        Returns:
            Configuration dictionary.
        """
        return self.to_dict()
    
    def set_value(self, key: str, value: Any, save: bool = True) -> bool:
        """
        Set a single configuration value.
        Alias for set() for compatibility.
        
        Args:
            key: Configuration key.
            value: Configuration value.
            save: Whether to save immediately.
            
        Returns:
            True if saved successfully, False otherwise.
        """
        return self.set(key, value, save)
    
    def __getitem__(self, key: str) -> Any:
        """Get item using bracket notation."""
        return self.config[key]
    
    def __setitem__(self, key: str, value: Any):
        """Set item using bracket notation."""
        self.config[key] = value
    
    def __contains__(self, key: str) -> bool:
        """Check if key exists."""
        return key in self.config
    
    def __str__(self) -> str:
        """String representation."""
        return json.dumps(self.config, indent=2)


# Global configuration instance
_config: Optional[Config] = None


def get_config(config_path: Optional[str] = None) -> Config:
    """
    Get global configuration instance.
    
    Args:
        config_path: Optional path to configuration file.
    
    Returns:
        Config instance.
    """
    global _config
    
    if _config is None:
        _config = Config(config_path)
    
    return _config


def reload_config() -> Config:
    """
    Reload global configuration.
    
    Returns:
        Config instance.
    """
    global _config
    
    if _config is not None:
        _config.load()
    
    return _config
