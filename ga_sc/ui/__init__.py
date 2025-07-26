"""
Widget package for SpearOfAdun application.
Contains refactored UI components split from the monolithic child_window.py.
"""

from .base_widget import BaseWidget
from .target_widget import TargetWidget
from .waypoints_widget import WaypointsWidget
from .settings_widget import SettingsWidget
from .results_widget import ResultsWidget
from .delegates import UnitBuildingDelegate, WaypointUnitsBuildingsDelegate

__all__ = [
    "BaseWidget",
    "TargetWidget",
    "WaypointsWidget",
    "SettingsWidget",
    "ResultsWidget",
    "UnitBuildingDelegate",
    "WaypointUnitsBuildingsDelegate"
]
