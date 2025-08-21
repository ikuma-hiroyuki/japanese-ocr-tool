"""Configuration manager for secure storage of API keys and settings."""

import os
import json
from pathlib import Path
from typing import Optional, Dict, Any

try:
    import keyring
    KEYRING_AVAILABLE = True
except ImportError:
    KEYRING_AVAILABLE = False


class ConfigManager:
    """Manages application configuration and API key storage."""
    
    CONFIG_FILE = "config.json"
    
    def __init__(self):
        """Initialize configuration manager."""
        self.config_dir = Path.home() / ".japanese-ocr-tool"
        self.config_dir.mkdir(exist_ok=True)
        self.config_path = self.config_dir / self.CONFIG_FILE
        
    def get_api_key(self) -> Optional[str]:
        """
        Get Google Cloud Vision API key path.
        
        Returns:
            API key path or None if not found
        """
        config = self.get_config()
        api_key = config.get("api_key")
        
        # Fallback to environment variable
        if not api_key:
            api_key = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
            
        return api_key
    
    def set_api_key(self, api_key: str) -> bool:
        """
        Set Google Cloud Vision API key path.
        
        Args:
            api_key: API key path to store
            
        Returns:
            True if successful, False otherwise
        """
        config = self.get_config()
        config["api_key"] = api_key
        return self.save_config(config)
    
    def get_gcs_bucket(self) -> Optional[str]:
        """
        Get GCS bucket name.
        
        Returns:
            Bucket name or None if not found
        """
        config = self.get_config()
        bucket = config.get("gcs_bucket")
        
        # Fallback to environment variable
        if not bucket:
            bucket = os.getenv("GCS_BUCKET_NAME")
            
        return bucket
    
    def set_gcs_bucket(self, bucket_name: str) -> bool:
        """
        Set GCS bucket name.
        
        Args:
            bucket_name: Bucket name to store
            
        Returns:
            True if successful, False otherwise
        """
        config = self.get_config()
        config["gcs_bucket"] = bucket_name
        return self.save_config(config)
    
    def get_config(self) -> Dict[str, Any]:
        """
        Get application configuration.
        
        Returns:
            Configuration dictionary
        """
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        
        # Return default configuration
        return {
            "window_size": [800, 600],
            "window_position": None,
            "default_orientation": "vertical",
            "default_output_format": "md",
            "default_language": "ja",
            "api_key": None,
            "gcs_bucket": None
        }
    
    def save_config(self, config: Dict[str, Any]) -> bool:
        """
        Save application configuration.
        
        Args:
            config: Configuration dictionary to save
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            return True
        except Exception:
            return False
    
    def has_credentials(self) -> bool:
        """
        Check if API credentials are configured.
        
        Returns:
            True if both API key and bucket are configured
        """
        api_key = self.get_api_key()
        bucket = self.get_gcs_bucket()
        return bool(api_key and bucket)
    
    def clear_credentials(self) -> bool:
        """
        Clear stored API credentials.
        
        Returns:
            True if successful, False otherwise
        """
        config = self.get_config()
        config["api_key"] = None
        config["gcs_bucket"] = None
        return self.save_config(config)