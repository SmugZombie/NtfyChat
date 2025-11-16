"""
Configuration management for NTFY Chat
"""

import os
import json
from pathlib import Path

class Config:
    def __init__(self):
        self.config_dir = Path.home() / ".ntfychat"
        self.config_file = self.config_dir / "config.json"
        self.config_dir.mkdir(exist_ok=True)
        self._config = self._load_config()
    
    def _load_config(self):
        """Load configuration from file"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}
    
    def _save_config(self):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self._config, f, indent=2)
        except IOError as e:
            raise Exception(f"Failed to save config: {e}")
    
    def get_username(self):
        """Get the current username"""
        return self._config.get('username')
    
    def set_username(self, username):
        """Set the username"""
        if not username or not username.strip():
            raise ValueError("Username cannot be empty")
        self._config['username'] = username.strip()
        self._save_config()
    
    def get_server_url(self):
        """Get the NTFY server URL"""
        return self._config.get('server_url', 'https://ntfy.sh')
    
    def set_server_url(self, url):
        """Set the NTFY server URL"""
        # Remove trailing slash if present
        url = url.rstrip('/')
        self._config['server_url'] = url
        self._save_config()
    
    def get_config_path(self):
        """Get the path to the config directory"""
        return str(self.config_dir)

