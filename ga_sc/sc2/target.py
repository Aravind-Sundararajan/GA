"""
SC2Target class for representing optimization targets.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from .waypoint import SC2Waypoint


@dataclass
class SC2Target:
    """
    Represents an optimization target for build order optimization.

    This corresponds to the C++ SC2Target class.
    """

    race: str = "Protoss"
    target_time: float = 300.0
    target_supply: int = 100
    units: Dict[str, int] = field(default_factory=dict)
    buildings: Dict[str, int] = field(default_factory=dict)
    upgrades: List[str] = field(default_factory=list)
    waypoints: List[SC2Waypoint] = field(default_factory=list)
    max_time: float = 600.0
    max_apm: int = 200

    def add_unit_target(self, unit_name: str, count: int):
        """Add a unit target."""
        self.units[unit_name] = count

    def add_building_target(self, building_name: str, count: int):
        """Add a building target."""
        self.buildings[building_name] = count

    def add_upgrade_target(self, upgrade_name: str):
        """Add an upgrade target."""
        if upgrade_name not in self.upgrades:
            self.upgrades.append(upgrade_name)

    def get_unit_target(self, unit_name: str) -> int:
        """Get the target count for a unit."""
        return self.units.get(unit_name, 0)

    def get_building_target(self, building_name: str) -> int:
        """Get the target count for a building."""
        return self.buildings.get(building_name, 0)

    def has_upgrade_target(self, upgrade_name: str) -> bool:
        """Check if an upgrade is a target."""
        return upgrade_name in self.upgrades

    def add_waypoint(self, waypoint: SC2Waypoint):
        """Add a waypoint to the target."""
        self.waypoints.append(waypoint)

    def get_waypoints(self) -> List[SC2Waypoint]:
        """Get all waypoints."""
        return self.waypoints.copy()

    def clear_waypoints(self):
        """Clear all waypoints."""
        self.waypoints.clear()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "race": self.race,
            "target_time": self.target_time,
            "target_supply": self.target_supply,
            "units": self.units.copy(),
            "buildings": self.buildings.copy(),
            "upgrades": self.upgrades.copy(),
            "waypoints": [waypoint.to_dict() for waypoint in self.waypoints],
            "max_time": self.max_time,
            "max_apm": self.max_apm
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SC2Target':
        """Create from dictionary."""
        waypoints_data = data.get("waypoints", [])
        waypoints = [SC2Waypoint.from_dict(wp_data) for wp_data in waypoints_data]
        
        return cls(
            race=data.get("race", "Protoss"),
            target_time=data.get("target_time", 300.0),
            target_supply=data.get("target_supply", 100),
            units=data.get("units", {}).copy(),
            buildings=data.get("buildings", {}).copy(),
            upgrades=data.get("upgrades", []).copy(),
            waypoints=waypoints,
            max_time=data.get("max_time", 600.0),
            max_apm=data.get("max_apm", 200)
        )
