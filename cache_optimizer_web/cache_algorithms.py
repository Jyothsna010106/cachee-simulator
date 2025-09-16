from collections import OrderedDict
from typing import Dict, List, Any, Optional

import random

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

class FIFOCache:
    """First-In, First-Out Cache Implementation"""
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()
        self.access_count = 0
        self.hit_count = 0
        self.miss_count = 0

    def access(self, app_name: str):
        self.access_count += 1
        result = {
            'hit': False,
            'cache_state': [],
            'evicted': None,
            'message': ''
        }

        if app_name in self.cache:
            self.hit_count += 1
            result['hit'] = True
            result['message'] = f"✅ Opened {app_name} (already in cache – quick!)"
        else:
            self.miss_count += 1
            evicted_app = None
            if len(self.cache) >= self.capacity:
                evicted_app = next(iter(self.cache))
                del self.cache[evicted_app]
                result['evicted'] = evicted_app
                result['message'] = f"❌ Opened {app_name} (cache full → removed {evicted_app} – FIFO rule)"
            else:
                result['message'] = f"✅ Opened {app_name} (added to cache)"
            self.cache[app_name] = True

        result['cache_state'] = list(self.cache.keys())
        return result

    def get_state(self):
        return list(self.cache.keys())

class RandomCache:
    """Random Replacement Cache Implementation"""
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()
        self.access_count = 0
        self.hit_count = 0
        self.miss_count = 0

    def access(self, app_name: str):
        self.access_count += 1
        result = {
            'hit': False,
            'cache_state': [],
            'evicted': None,
            'message': ''
        }

        if app_name in self.cache:
            self.hit_count += 1
            result['hit'] = True
            result['message'] = f"✅ Opened {app_name} (already in cache – quick!)"
        else:
            self.miss_count += 1
            evicted_app = None
            if len(self.cache) >= self.capacity:
                evicted_app = random.choice(list(self.cache.keys()))
                del self.cache[evicted_app]
                result['evicted'] = evicted_app
                result['message'] = f"❌ Opened {app_name} (cache full → removed {evicted_app} – Random rule)"
            else:
                result['message'] = f"✅ Opened {app_name} (added to cache)"
            self.cache[app_name] = True

        result['cache_state'] = list(self.cache.keys())
        return result

    def get_state(self):
        return list(self.cache.keys())

class ClockCache:
    """Clock/Second Chance Cache Implementation"""
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = []  # List of (app_name, ref_bit)
        self.cache_map = {}  # app_name -> index in cache
        self.pointer = 0
        self.access_count = 0
        self.hit_count = 0
        self.miss_count = 0

    def access(self, app_name: str):
        self.access_count += 1
        result = {
            'hit': False,
            'cache_state': [],
            'evicted': None,
            'message': ''
        }

        # Check if app is already in cache
        if app_name in self.cache_map:
            idx = self.cache_map[app_name]
            self.cache[idx] = (app_name, 1)  # Set reference bit
            self.hit_count += 1
            result['hit'] = True
            result['message'] = f"✅ Opened {app_name} (already in cache – quick!)"
        else:
            self.miss_count += 1
            evicted_app = None
            if len(self.cache) < self.capacity:
                self.cache.append((app_name, 1))
                self.cache_map[app_name] = len(self.cache) - 1
                result['message'] = f"✅ Opened {app_name} (added to cache)"
            else:
                # Clock replacement
                while True:
                    curr_app, ref_bit = self.cache[self.pointer]
                    if ref_bit == 0:
                        evicted_app = curr_app
                        del self.cache_map[evicted_app]
                        self.cache[self.pointer] = (app_name, 1)
                        self.cache_map[app_name] = self.pointer
                        result['evicted'] = evicted_app
                        result['message'] = f"❌ Opened {app_name} (cache full → removed {evicted_app} – Clock rule)"
                        self.pointer = (self.pointer + 1) % self.capacity
                        break
                    else:
                        # Give second chance
                        self.cache[self.pointer] = (curr_app, 0)
                        self.pointer = (self.pointer + 1) % self.capacity
        result['cache_state'] = [app for app, _ in self.cache]
        return result

    def get_state(self):
        return [app for app, _ in self.cache]