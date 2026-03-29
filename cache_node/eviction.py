"""
=============================================================================
FILE 2: Eviction Policies
=============================================================================

BUILD ORDER: Implement this AFTER cache.py works.

WHAT IS EVICTION?
    When the cache is full and a new item arrives, we must REMOVE something
    to make room. The "eviction policy" decides WHAT to remove.

    Think of it like a nightclub at full capacity — someone has to leave
    before a new person can enter. The bouncer (eviction policy) decides who.

COMMON POLICIES:
    - LRU (Least Recently Used): Remove the item nobody has asked for recently.
      → Great for most workloads. Used by Redis, Memcached.
    - LFU (Least Frequently Used): Remove the item with fewest total accesses.
      → Better when some items are "hot" forever (e.g., homepage data).
    - FIFO (First In, First Out): Remove the oldest item.
      → Simple but often suboptimal.
    - Random: Remove a random item.
      → Surprisingly decent! And very fast.

DESIGN PATTERN: Strategy Pattern
    We define a common interface (EvictionPolicy) and multiple implementations.
    The Cache class doesn't care WHICH policy it uses — it just calls evict().
    You can swap policies without changing the Cache class at all.

    WHY THIS PATTERN?
        Without it, you'd have if/elif chains in Cache:
            if policy == "lru": ...
            elif policy == "lfu": ...
        That's fragile. Adding a new policy means editing Cache.
        With Strategy Pattern, you just create a new class. Cache stays untouched.
=============================================================================
"""

from abc import ABC, abstractmethod
from typing import Dict, Optional


class EvictionPolicy(ABC):
    """
    Abstract base class for eviction policies.

    WHAT IS ABC?
        ABC = Abstract Base Class. It's Python's way of saying:
        "Any class that inherits from me MUST implement these methods."
        If you forget to implement evict(), Python will raise an error
        when you try to create an instance.

    WHY USE IT?
        It's a CONTRACT. It guarantees that every eviction policy has
        the same interface, so Cache can use any of them interchangeably.

    TODO: You don't need to change this class. Just understand it.
    """

    @abstractmethod
    def evict(self, store: dict) -> Optional[str]:
        """
        Given the cache store (dict of key → CacheEntry), decide which
        key to evict. Return the key to remove, or None if nothing to evict.
        """
        pass


class LRUPolicy(EvictionPolicy):
    """
    Least Recently Used: evict the item with the oldest last_accessed time.

    TODO: Implement the evict() method.

    LOGIC:
        1. If store is empty, return None
        2. Find the key whose CacheEntry has the smallest last_accessed value
        3. Return that key (the Cache will delete it)

    HINT:
        min(store, key=lambda k: store[k].last_accessed)
        ↑ This finds the dict key whose entry has the smallest last_accessed.

    EXAMPLE:
        store = {
            "a": CacheEntry(last_accessed=100),  ← oldest, EVICT THIS
            "b": CacheEntry(last_accessed=200),
            "c": CacheEntry(last_accessed=150),
        }
        evict() should return "a"
    """

    def evict(self, store: dict) -> Optional[str]:
        pass


class LFUPolicy(EvictionPolicy):
    """
    Least Frequently Used: evict the item accessed the fewest times.

    NOTE: For this to work, CacheEntry needs an access_count attribute.
          You'll need to add `self.access_count = 0` in CacheEntry.__init__
          and increment it in CacheEntry.touch().

    TODO: Implement the evict() method.

    LOGIC:
        1. If store is empty, return None
        2. Find the key whose CacheEntry has the smallest access_count
        3. On ties, pick the one with oldest last_accessed (LRU as tiebreaker)

    HINT:
        min(store, key=lambda k: (store[k].access_count, store[k].last_accessed))
        ↑ Tuple comparison: Python compares first element, then second on tie.

    BONUS CHALLENGE: Implement this after LRU works. It requires you to go
    back to cache.py and add access_count tracking.
    """

    def evict(self, store: dict) -> Optional[str]:
        pass


class FIFOPolicy(EvictionPolicy):
    """
    First In, First Out: evict the item that was created earliest.

    TODO: Implement the evict() method.

    LOGIC:
        1. If store is empty, return None
        2. Find the key whose CacheEntry has the smallest created_at
        3. Return that key

    HINT: Same pattern as LRU but use created_at instead of last_accessed.

    WHY IS FIFO USUALLY WORSE THAN LRU?
        Imagine you cache a product that's accessed 1000 times/second.
        With FIFO, it gets evicted just because it's "old" — even though
        it's extremely popular. LRU would keep it because it's constantly
        being accessed.
    """

    def evict(self, store: dict) -> Optional[str]:
        pass
