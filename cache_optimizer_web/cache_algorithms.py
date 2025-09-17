from collections import OrderedDict
from typing import Dict, List, Any, Optional

import random

class HashingCache:
    """Hash-based cache with selectable collision strategy.

    Strategies supported:
      - direct: direct-mapped (replace on collision)
      - linear: open addressing with linear probing
      - quadratic: open addressing with quadratic probing (c1=1, c2=3)
      - double: open addressing with double hashing (secondary hash)
    """

    def __init__(self, capacity: int, strategy: str = 'direct'):
        self.capacity = max(1, capacity)
        self.strategy = strategy
        self.slots: List[Optional[str]] = [None] * self.capacity
        self.access_count = 0
        self.hit_count = 0
        self.miss_count = 0

    def _h1(self, key: str) -> int:
        return abs(hash(key)) % self.capacity

    def _h2(self, key: str) -> int:
        # Ensure non-zero step for double hashing
        step = 1 + (abs(hash(key + '#salt')) % (self.capacity - 1)) if self.capacity > 1 else 1
        return step

    def _probe_sequence(self, key: str):
        base = self._h1(key)
        if self.strategy == 'direct':
            yield base
            return
        elif self.strategy == 'linear':
            for i in range(self.capacity):
                yield (base + i) % self.capacity
        elif self.strategy == 'quadratic':
            c1, c2 = 1, 3
            for i in range(self.capacity):
                yield (base + c1 * i + c2 * i * i) % self.capacity
        elif self.strategy == 'double':
            step = self._h2(key)
            for i in range(self.capacity):
                yield (base + i * step) % self.capacity
        else:
            # Fallback to direct
            yield base

    def access(self, app_name: str) -> Dict[str, Any]:
        self.access_count += 1
        result: Dict[str, Any] = {
            'hit': False,
            'cache_state': [],
            'evicted': None,
            'message': ''
        }

        # Search for hit or insertion spot depending on strategy
        found_index: Optional[int] = None
        empty_index: Optional[int] = None
        collided_index: Optional[int] = None

        for idx in self._probe_sequence(app_name):
            current = self.slots[idx]
            if current == app_name:
                found_index = idx
                break
            if current is None and empty_index is None:
                empty_index = idx
                # For open addressing we still check for hit earlier in sequence
                if self.strategy == 'direct':
                    break
            elif current is not None and collided_index is None and self.strategy == 'direct':
                collided_index = idx
                break

        if found_index is not None:
            self.hit_count += 1
            result['hit'] = True
            result['message'] = f"✅ Opened {app_name} (hash-{self.strategy} slot {found_index} – quick!)"
        else:
            self.miss_count += 1
            if self.strategy == 'direct':
                idx = collided_index if collided_index is not None else self._h1(app_name)
                evicted = self.slots[idx]
                if evicted is not None:
                    result['evicted'] = evicted
                    result['message'] = (
                        f"❌ Opened {app_name} (slot {idx} occupied by {evicted} → replaced – Hashing direct)"
                    )
                else:
                    result['message'] = f"✅ Opened {app_name} (placed in hash slot {idx})"
                self.slots[idx] = app_name
            else:
                # Open addressing
                if empty_index is None:
                    # Table is full; evict at base index
                    idx = self._h1(app_name)
                    evicted = self.slots[idx]
                    result['evicted'] = evicted
                    result['message'] = (
                        f"❌ Opened {app_name} (table full → replaced {evicted} at base slot {idx})"
                    )
                    self.slots[idx] = app_name
                else:
                    idx = empty_index
                    result['message'] = f"✅ Opened {app_name} (placed via {self.strategy} probing at slot {idx})"
                    self.slots[idx] = app_name

        result['cache_state'] = [app for app in self.slots if app is not None]
        return result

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