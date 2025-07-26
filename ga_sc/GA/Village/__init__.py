"""
Village module for multi-threaded genetic algorithm optimization.

This module provides multi-threaded genetic algorithm villages that can run populations in parallel.
"""

from .village import GAVillage, VillageManager, VillageStats

__all__ = ['GAVillage', 'VillageManager', 'VillageStats']
