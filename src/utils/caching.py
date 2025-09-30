"""
Caching utilities for workflow execution.
"""

import json
import hashlib
import os
import time
from typing import Any, Optional, Dict
import pickle


class WorkflowCache:
    """Simple file-based cache for workflow results."""
    
    def __init__(self, cache_dir: str = "cache"):
        """Initialize the cache."""
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
    
    def _get_cache_path(self, key: str) -> str:
        """Get cache file path for a key."""
        return os.path.join(self.cache_dir, f"{key}.cache")
    
    async def get(self, key: str) -> Optional[Any]:
        """Get cached value."""
        cache_path = self._get_cache_path(key)
        
        if not os.path.exists(cache_path):
            return None
        
        try:
            with open(cache_path, 'rb') as f:
                cache_data = pickle.load(f)
            
            # Check expiry
            if cache_data['expires_at'] < time.time():
                os.remove(cache_path)
                return None
            
            return cache_data['value']
        
        except Exception:
            # Remove corrupted cache file
            if os.path.exists(cache_path):
                os.remove(cache_path)
            return None
    
    async def set(self, key: str, value: Any, ttl: int = 3600):
        """Set cached value."""
        cache_path = self._get_cache_path(key)
        
        cache_data = {
            'value': value,
            'expires_at': time.time() + ttl,
            'created_at': time.time()
        }
        
        try:
            with open(cache_path, 'wb') as f:
                pickle.dump(cache_data, f)
        except Exception:
            pass  # Cache failure shouldn't break execution
    
    def clear(self):
        """Clear all cached data."""
        for filename in os.listdir(self.cache_dir):
            if filename.endswith('.cache'):
                os.remove(os.path.join(self.cache_dir, filename))