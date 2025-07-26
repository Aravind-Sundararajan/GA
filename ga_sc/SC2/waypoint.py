"""
SC2Waypoint class for representing waypoints in build orders.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field


@dataclass
class SC2Waypoint:
    """
    Represents a waypoint in a StarCraft 2 build order.

    This corresponds to the C++ SC2Waypoint class.
    """

    time: float  # Time in seconds
    supply: int  # Supply count at this waypoint
    units: Dict[str, int] = field(default_factory=dict)  # Unit name -> count
    buildings: Dict[str, int] = field(
        default_factory=dict)  # Building name -> count
    upgrades: List[str] = field(default_factory=list)  # Upgrades to have
    description: Optional[str] = None

    def __post_init__(self):
        """Initialize the waypoint after creation."""
        if self.description is None:
            self.description = f"Waypoint at {self.time}s, {self.supply} supply"

    def get_time(self) -> float:
        """Get the waypoint time in seconds."""
        return self.time

    def get_supply(self) -> int:
        """Get the supply count at this waypoint."""
        return self.supply

    def get_units(self) -> Dict[str, int]:
        """Get the target units and their counts."""
        return self.units.copy()

    def get_buildings(self) -> Dict[str, int]:
        """Get the target buildings and their counts."""
        return self.buildings.copy()

    def get_upgrades(self) -> List[str]:
        """Get the target upgrades."""
        return self.upgrades.copy()

    def get_description(self) -> str:
        """Get the waypoint description."""
        return self.description

    def add_unit(self, unit_name: str, count: int = 1):
        """Add a unit target to this waypoint."""
        self.units[unit_name] = self.units.get(unit_name, 0) + count

    def add_building(self, building_name: str, count: int = 1):
        """Add a building target to this waypoint."""
        self.buildings[building_name] = self.buildings.get(
            building_name, 0) + count

    def add_upgrade(self, upgrade_name: str):
        """Add an upgrade target to this waypoint."""
        if upgrade_name not in self.upgrades:
            self.upgrades.append(upgrade_name)

    def remove_unit(self, unit_name: str):
        """Remove a unit target from this waypoint."""
        if unit_name in self.units:
            del self.units[unit_name]

    def remove_building(self, building_name: str):
        """Remove a building target from this waypoint."""
        if building_name in self.buildings:
            del self.buildings[building_name]

    def remove_upgrade(self, upgrade_name: str):
        """Remove an upgrade target from this waypoint."""
        if upgrade_name in self.upgrades:
            self.upgrades.remove(upgrade_name)

    def get_total_units(self) -> int:
        """Get the total number of units targeted."""
        return sum(self.units.values())

    def get_total_buildings(self) -> int:
        """Get the total number of buildings targeted."""
        return sum(self.buildings.values())

    def get_total_upgrades(self) -> int:
        """Get the total number of upgrades targeted."""
        return len(self.upgrades)

    def is_empty(self) -> bool:
        """Check if this waypoint has no targets."""
        return (len(self.units) == 0 and
                len(self.buildings) == 0 and
                len(self.upgrades) == 0)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "time": self.time,
            "supply": self.supply,
            "units": self.units,
            "buildings": self.buildings,
            "upgrades": self.upgrades,
            "description": self.description
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SC2Waypoint':
        """Create from dictionary."""
        return cls(
            time=data["time"],
            supply=data["supply"],
            units=data.get("units", {}),
            buildings=data.get("buildings", {}),
            upgrades=data.get("upgrades", []),
            description=data.get("description")
        )

    def __str__(self) -> str:
        """String representation."""
        return f"Waypoint({self.time}s, {self.supply} supply)"

    def __repr__(self) -> str:
        """Detailed string representation."""
        return f"SC2Waypoint(time={self.time}, supply={self.supply}, units={len(self.units)}, buildings={len(self.buildings)})"
