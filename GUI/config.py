"""
Configuration and constants for NetSentinel GUI application.
Handles settings persistence and application-wide constants.
"""

import json
import os
from typing import Dict, Any

class Config:
    """Application configuration manager with persistence."""
    
    CONFIG_FILE = "netssentinel_config.json"
    
    # Default configuration
    DEFAULTS = {
        "last_com_port": "COM3",
        "baud_rate": 115200,
        "theme": "dark",
        "auto_connect": False,
        "log_file_path": "./logs",
        "max_log_entries": 1000,
        "enable_sound_alerts": True,
        "window_width": 1400,
        "window_height": 900,
        "enable_stats": True,
    }
    
    # Color Scheme
    COLORS = {
        "bg_primary": "#1a1a1a",
        "bg_secondary": "#252525",
        "bg_tertiary": "#303030",
        "accent_primary": "#00d4ff",
        "accent_secondary": "#0099cc",
        "success": "#00ff88",
        "danger": "#ff4444",
        "warning": "#ffaa00",
        "info": "#00d4ff",
        "text_primary": "#e0e0e0",
        "text_secondary": "#a0a0a0",
        "border": "#404040",
    }
    
    # Typography
    FONTS = {
        "title": ("Segoe UI", 24, "bold"),
        "header": ("Segoe UI", 16, "bold"),
        "subheader": ("Segoe UI", 14, "bold"),
        "body": ("Segoe UI", 12, "normal"),
        "small": ("Segoe UI", 10, "normal"),
        "mono": ("Courier New", 11, "normal"),
    }
    
    def __init__(self):
        """Initialize configuration from file or defaults."""
        self.config: Dict[str, Any] = self.DEFAULTS.copy()
        self.load()
    
    def load(self) -> None:
        """Load configuration from JSON file."""
        if os.path.exists(self.CONFIG_FILE):
            try:
                with open(self.CONFIG_FILE, 'r') as f:
                    saved = json.load(f)
                    self.config.update(saved)
            except Exception as e:
                print(f"Error loading config: {e}")
    
    def save(self) -> None:
        """Save current configuration to JSON file."""
        try:
            with open(self.CONFIG_FILE, 'w') as f:
                json.dump(self.config, f, indent=4)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value."""
        self.config[key] = value
        self.save()


# Global configuration instance
config = Config()
