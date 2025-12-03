"""
Configuration Manager
Handles loading and saving config.json from %APPDATA%/MemoryShopKeychain/
"""

import json
import os
from pathlib import Path
from typing import Dict


class ConfigManager:
    """
    Manages application configuration.
    """
    
    def __init__(self):
        # Windows: %APPDATA%/MemoryShopKeychain/config.json
        # Fallback to local config.json if APPDATA not set
        if os.name == 'nt':  # Windows
            appdata = os.getenv('APPDATA')
            if appdata:
                self.config_dir = Path(appdata) / 'MemoryShopKeychain'
                self.config_dir.mkdir(parents=True, exist_ok=True)
                self.config_path = self.config_dir / 'config.json'
            else:
                # Fallback to project root
                self.config_path = Path(__file__).parent.parent / 'config.json'
        else:
            # macOS/Linux
            self.config_dir = Path.home() / '.config' / 'MemoryShopKeychain'
            self.config_dir.mkdir(parents=True, exist_ok=True)
            self.config_path = self.config_dir / 'config.json'
        
        self.default_config = {
            "incoming_folder": "orders/incoming",
            "archive_folder": "orders/archive",
            "default_source": "all",
            "allowed_sources": ["newbury", "harvard", "online"],
            "printer_name": "",
            "printer_mappings": {},
            "auto_delete_minutes": 60,
            "web_port": 5001
        }
    
    def load_config(self) -> Dict:
        """
        Load configuration from file.
        
        Returns:
            Dictionary with configuration values
        """
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                    # Merge with defaults to ensure all keys exist
                    merged = self.default_config.copy()
                    merged.update(config)
                    return merged
            except Exception as e:
                print(f"Error loading config: {e}")
                return self.default_config.copy()
        return self.default_config.copy()
    
    def save_config(self, config: Dict) -> None:
        """
        Save configuration to file.
        
        Args:
            config: Configuration dictionary to save
        """
        try:
            # Ensure directory exists
            if self.config_path.parent != Path(__file__).parent.parent:
                self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
            raise
    
    def get(self, key: str, default=None):
        """
        Get a configuration value.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        config = self.load_config()
        return config.get(key, default)

