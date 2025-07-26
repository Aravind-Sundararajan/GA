"""
StarCraft 2 enumerations.

This module defines the basic enumerations used throughout the SC2 game logic.
"""

from enum import IntEnum, auto


class SC2Race(IntEnum):
    """StarCraft 2 race enumeration."""
    PROTOSS = 0
    TERRAN = 1
    ZERG = 2


class SC2SourceType(IntEnum):
    """Source type enumeration for events and commands."""
    NONE = -1
    UNIT = 0
    BUILDING = 1


def race_to_string(race: SC2Race) -> str:
    """Convert race enum to string representation."""
    race_names = {
        SC2Race.PROTOSS: "Protoss",
        SC2Race.TERRAN: "Terran",
        SC2Race.ZERG: "Zerg"
    }
    return race_names.get(race, "Unknown")
