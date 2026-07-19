"""
StarCraft 2 game simulation components.

This module provides Python implementations of the SC2 game logic
from the original C++ SCFusion project.
"""

from ga_sc.sc2.enums import SC2Race, SC2SourceType
from ga_sc.sc2.defines import (
    SC2_BUILDING_ID_LIMIT,
    SC2_BUILDING_TRACKING_LIMIT,
    SC2_UNIT_ID_LIMIT,
    SC2_UNIT_TRACKING_LIMIT,
    SC2_RESEARCH_ID_LIMIT,
)
from ga_sc.sc2.state import SC2State

__all__ = [
    'SC2Race',
    'SC2SourceType',
    'SC2_BUILDING_ID_LIMIT',
    'SC2_BUILDING_TRACKING_LIMIT',
    'SC2_UNIT_ID_LIMIT',
    'SC2_UNIT_TRACKING_LIMIT',
    'SC2_RESEARCH_ID_LIMIT',
    'SC2State',
]
