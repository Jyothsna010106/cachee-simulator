from collections import OrderedDict
from typing import Dict, List, Any, Optional

class LRUCache:
    """Least Recently Used Cache Implementation"""
    
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()
        self.access_count = 0
        self.hit_count = 0
        self.miss_count = 0
    
    def access(self, app_name: str) -> Dict[str, Any]:
        """Access an app and return cache operation result"""
        self.access_count += 1
        result = {
            'hit': False,
            'cache_state': [],
            'evicted': None,
            'message': ''
        }
        
        if app_name in self.cache:
            # Cache hit - move to end (most recently used)
            self.cache.move_to_end(app_name)
            self.hit_count += 1
            result['hit'] = True
            result['message'] = f"✅ Opened {app_name} (already in cache – quick!)"
        else:
            # Cache miss
            self.miss_count += 1
            evicted_app = None
            
            if len(self.cache) >= self.capacity:
                # Remove least recently used (first item)
                evicted_app = next(iter(self.cache))
                del self.cache[evicted_app]
                result['evicted'] = evicted_app
                result['message'] = f"❌ Opened {app_name} (cache full → removed {evicted_app} – LRU rule)"
            else:
                result['message'] = f"✅ Opened {app_name} (added to cache)"
            
            # Add new app
            self.cache[app_name] = True
        
        result['cache_state'] = list(self.cache.keys())
        return result
    
    def get_state(self) -> List[str]:
        """Get current cache state"""
        return list(self.cache.keys())
    
    def get_stats(self) -> Dict[str, int]:
        """Get cache statistics"""
        return {
            'total_accesses': self.access_count,
            'hits': self.hit_count,
            'misses': self.miss_count,
            'hit_rate': (self.hit_count / self.access_count * 100) if self.access_count > 0 else 0
        }

class LFUCache:
    """Least Frequently Used Cache Implementation"""
    
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = {}  # app_name -> True
        self.frequencies = {}  # app_name -> frequency count
        self.access_order = {}  # app_name -> access_order (for tie-breaking)
        self.access_count = 0
        self.hit_count = 0
        self.miss_count = 0
    
    def access(self, app_name: str) -> Dict[str, Any]:
        """Access an app and return cache operation result"""
        self.access_count += 1
        result = {
            'hit': False,
            'cache_state': [],
            'evicted': None,
            'message': ''
        }
        
        if app_name in self.cache:
            # Cache hit - increment frequency
            self.frequencies[app_name] += 1
            self.access_order[app_name] = self.access_count
            self.hit_count += 1
            result['hit'] = True
            result['message'] = f"✅ Opened {app_name} (already in cache – quick!)"
        else:
            # Cache miss
            self.miss_count += 1
            evicted_app = None
            
            if len(self.cache) >= self.capacity:
                # Find least frequently used app (with earliest access for tie-breaking)
                min_freq = min(self.frequencies.values())
                lfu_candidates = [app for app, freq in self.frequencies.items() if freq == min_freq]
                
                # If tie, remove the one accessed earliest
                evicted_app = min(lfu_candidates, key=lambda x: self.access_order[x])
                
                # Remove from all tracking structures
                del self.cache[evicted_app]
                del self.frequencies[evicted_app]
                del self.access_order[evicted_app]
                
                result['evicted'] = evicted_app
                result['message'] = f"❌ Opened {app_name} (cache full → removed {evicted_app} – LFU rule)"
            else:
                result['message'] = f"✅ Opened {app_name} (added to cache)"
            
            # Add new app
            self.cache[app_name] = True
            self.frequencies[app_name] = 1
            self.access_order[app_name] = self.access_count
        
        result['cache_state'] = list(self.cache.keys())
        return result
    
    def get_state(self) -> List[str]:
        """Get current cache state"""
        return list(self.cache.keys())
    
    def get_stats(self) -> Dict[str, int]:
        """Get cache statistics"""
        return {
            'total_accesses': self.access_count,
            'hits': self.hit_count,
            'misses': self.miss_count,
            'hit_rate': (self.hit_count / self.access_count * 100) if self.access_count > 0 else 0
        }
