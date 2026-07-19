"""
StarCraft 2 constants and definitions.

This module defines the constants and limits used throughout the SC2 game logic.
"""

# Building limits
SC2_BUILDING_ID_LIMIT = 32
SC2_BUILDING_TRACKING_LIMIT = 8

# Unit limits
SC2_UNIT_ID_LIMIT = 32
SC2_UNIT_TRACKING_LIMIT = 8

# Research limits
SC2_RESEARCH_ID_LIMIT = 64

# Type aliases for flags (using int for Python)
SC2BuildingFlags = int
SC2UnitFlags = int
SC2ResearchFlags = int
SC2BuildingStatusFlags = int
SC2UnitStatusFlags = int
