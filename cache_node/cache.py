"""
=============================================================================
FILE 1: In-Memory Cache with TTL (Time-To-Live)
=============================================================================

BUILD ORDER: This is the FIRST file you should implement.

WHAT IS THIS?
    A simple key-value store that lives in memory (Python dict).
    Think of it like a Python dictionary, but with two superpowers:
      1. Keys can AUTO-EXPIRE after a certain time (TTL).
      2. It has a MAX SIZE — when full, old items get kicked out (eviction).

WHY DO WE NEED THIS?
    Databases are slow (disk I/O). Caches are fast (RAM).
    Example: If 1000 users request the same product page, instead of
    querying the DB 1000 times, we query once, cache it, and serve
    the cached version 999 times.

WHAT WOULD HAPPEN WITHOUT TTL?
    Stale data! If a product price changes in the DB, the cache would
    keep serving the OLD price forever. TTL ensures data refreshes.

DESIGN PATTERN: This follows the "Single Responsibility Principle" —
    This class ONLY handles storing/retrieving data. It doesn't know
    about HTTP, networks, or routing. That's someone else's job.

HINT ON DATA STRUCTURE:
    Store each entry as: {key: {"value": ..., "expires_at": ..., "last_accessed": ...}}
    - "value" is the actual data
    - "expires_at" is a timestamp (when this entry should die)
    - "last_accessed" is a timestamp (used for LRU eviction later)
=============================================================================
"""

import time
from typing import Any, Optional 

from logger import get_logger                                                                                                                          
logger = get_logger("cache-node") 


class CacheEntry:
    """
    Represents a single item stored in the cache.
    """

    def __init__(self, value: Any, ttl: int):
        self.value = value
        self.ttl = ttl
        self.created_at = time.time()
        self.expires_at = time.time() + ttl
        self.last_accessed = time.time()
        
    

    def is_expired(self) -> bool:
        """
        Check if this cache entry has expired.
        """
        if time.time() > self.expires_at:
            return True
        return False

    def touch(self):
        """
        Update the last_accessed timestamp to NOW.
        """
        self.last_accessed = time.time()


class Cache:
    """
    In-memory key-value cache with TTL and max size.
    """

    def __init__(self, max_size: int = 100, default_ttl: int = 60):
        self._store = {}
        self._max_size = max_size
        self._default_ttl = default_ttl
        self._hits = 0 
        self._misses = 0

    def get(self, key: str) -> Optional[Any]:
        """
        Retrieve a value from the cache.
        """
        try:
            if key not in self._store:
                self._misses += 1
                return None
            
            entry = self._store[key]
            
            if entry.is_expired():
                del self._store[key]
                self._misses +=1
                return None
            
            entry.touch()
            self._hits += 1
            return entry.value
        
        except Exception as e:
            self._misses +=1
            
   

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """
        Store a value in the cache.
        """
        ttl = ttl if ttl is not None else self._default_ttl
        
        # If key already exists in the store
        if key in self._store:
            self._store[key] = CacheEntry(value, ttl)
            return
        
        # If key doesn't exits in store, if store is full
        if len(self._store) >= self._max_size:
            self._evict()
        
        self._store[key] = CacheEntry(value, ttl)
        return
            
            

    def delete(self, key: str) -> bool:
        """
        Remove a key from the cache.
        """
        if key in self._store:
            self._store.pop(key, None)
            return True
        return False

    def _evict(self) -> None:
        """
        Remove the least recently used (LRU) entry to make space.
        """
        
        # List of all expired keys
        expired_key = [k for k, v in self._store.items() if v.is_expired()]
        for k in expired_key:
            del self._store[k]
        
        # Finding the key with minimum last_accessed
        if len(self._store) >= self._max_size:
            lru_key = min(self._store, key = lambda k: self._store[k].last_accessed)
            del self._store[lru_key]

    def clear(self) -> None:
        """
        Remove ALL entries from the cache.
        """
        self._store.clear()
        self._misses = 0
        self._hits = 0 

    def stats(self) -> dict:
        """
        Return cache statistics for monitoring.
        """
    
        hit_ratio = self._hits / (self._hits + self._misses) if (self._hits + self._misses) != 0 else 0
        return {
            "size": len(self._store),
            "max_size" : self._max_size,
            "hits": self._hits,
            "misses": self._misses,
            "hit_ratio": hit_ratio,
            "keys": list(self._store.keys())            
        } 

    def cleanup_expired(self) -> int:
        """
        Remove all expired entries. Return count of removed entries.
        """
        expired_keys = [k for k,v in self._store.items() if v.is_expired()]
        for k in expired_keys:
            del self._store[k]
        return len(expired_keys)
