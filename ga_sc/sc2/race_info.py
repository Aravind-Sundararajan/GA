"""
SC2RaceInfo class for managing StarCraft 2 race information.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from ga_sc.sc2.race_types import RaceType
from ga_sc.sc2.race_data import RACE_DATA


@dataclass
class SC2RaceInfo:
    """
    Contains information about a StarCraft 2 race.

    This corresponds to the C++ SC2RaceInfo class.
    """

    race_type: RaceType
    name: str
    description: Optional[str] = None
    units: Dict[str, Any] = field(default_factory=dict)
    buildings: Dict[str, Any] = field(default_factory=dict)
    upgrades: Dict[str, Any] = field(default_factory=dict)
    mechanics: Dict[str, Any] = field(default_factory=dict)
    tech_tree: Dict[str, List[str]] = field(default_factory=dict)

    def __post_init__(self):
        """Initialize the race info after creation."""
        if self.description is None:
            self.description = f"StarCraft II {self.name} race"

        # Load comprehensive race data if available
        if self.race_type in RACE_DATA:
            race_data = RACE_DATA[self.race_type]
            self.units.update(race_data.get("units", {}))
            self.buildings.update(race_data.get("buildings", {}))
            self.mechanics.update(race_data.get("mechanics", {}))
            self.tech_tree.update(race_data.get("tech_tree", {}))

    def get_race_type(self) -> RaceType:
        """Get the race type."""
        return self.race_type

    def get_name(self) -> str:
        """Get the race name."""
        return self.name

    def get_description(self) -> str:
        """Get the race description."""
        return self.description

    def get_units(self) -> Dict[str, Any]:
        """Get all units for this race."""
        return self.units

    def get_buildings(self) -> Dict[str, Any]:
        """Get all buildings for this race."""
        return self.buildings

    def get_upgrades(self) -> Dict[str, Any]:
        """Get all upgrades for this race."""
        return self.upgrades

    def get_mechanics(self) -> Dict[str, Any]:
        """Get race-specific mechanics."""
        return self.mechanics

    def get_tech_tree(self) -> Dict[str, List[str]]:
        """Get the tech tree dependencies."""
        return self.tech_tree

    def add_unit(self, unit_name: str, unit_data: Any):
        """Add a unit to this race."""
        self.units[unit_name] = unit_data

    def add_building(self, building_name: str, building_data: Any):
        """Add a building to this race."""
        self.buildings[building_name] = building_data

    def add_upgrade(self, upgrade_name: str, upgrade_data: Any):
        """Add an upgrade to this race."""
        self.upgrades[upgrade_name] = upgrade_data

    def get_unit(self, unit_name: str) -> Optional[Any]:
        """Get a specific unit by name."""
        return self.units.get(unit_name)

    def get_building(self, building_name: str) -> Optional[Any]:
        """Get a specific building by name."""
        return self.buildings.get(building_name)

    def get_upgrade(self, upgrade_name: str) -> Optional[Any]:
        """Get a specific upgrade by name."""
        return self.upgrades.get(upgrade_name)

    def get_mechanic(self, mechanic_name: str) -> Optional[Any]:
        """Get a specific race mechanic by name."""
        return self.mechanics.get(mechanic_name)

    def get_unit_requirements(self, unit_name: str) -> List[str]:
        """Get the building requirements for a unit."""
        unit_data = self.get_unit(unit_name)
        if unit_data:
            return unit_data.get("requirements", [])
        return []

    def get_building_requirements(self, building_name: str) -> List[str]:
        """Get the building requirements for a building."""
        building_data = self.get_building(building_name)
        if building_data:
            return building_data.get("requirements", [])
        return []

    def can_build_unit(self, unit_name: str, available_buildings: List[str]) -> bool:
        """Check if a unit can be built with the available buildings."""
        requirements = self.get_unit_requirements(unit_name)
        return all(req in available_buildings for req in requirements)

    def can_build_building(self, building_name: str, available_buildings: List[str]) -> bool:
        """Check if a building can be built with the available buildings."""
        requirements = self.get_building_requirements(building_name)
        return all(req in available_buildings for req in requirements)

    def get_worker_units(self) -> List[str]:
        """Get all worker units for this race."""
        return [name for name, data in self.units.items()
                if data.get("is_worker", False)]

    def get_combat_units(self) -> List[str]:
        """Get all combat units for this race."""
        return [name for name, data in self.units.items()
                if not data.get("is_worker", False) and data.get("damage", 0) > 0]

    def get_support_units(self) -> List[str]:
        """Get all support units for this race."""
        return [name for name, data in self.units.items()
                if not data.get("is_worker", False) and data.get("damage", 0) == 0]

    def get_production_buildings(self) -> List[str]:
        """Get all buildings that can produce units."""
        return [name for name, data in self.buildings.items()
                if data.get("can_produce", [])]

    def get_research_buildings(self) -> List[str]:
        """Get all buildings that can research upgrades."""
        return [name for name, data in self.buildings.items()
                if data.get("can_research", [])]

    def get_units_produced_by(self, building_name: str) -> List[str]:
        """Get all units that can be produced by a specific building."""
        building_data = self.get_building(building_name)
        if building_data:
            return building_data.get("can_produce", [])
        return []

    def get_upgrades_researched_by(self, building_name: str) -> List[str]:
        """Get all upgrades that can be researched by a specific building."""
        building_data = self.get_building(building_name)
        if building_data:
            return building_data.get("can_research", [])
        return []

    def get_tech_path(self, target_unit: str) -> List[str]:
        """Get the tech path required to build a specific unit."""
        if target_unit not in self.units:
            return []

        path = []
        requirements = self.get_unit_requirements(target_unit)

        for req in requirements:
            if req not in path:
                path.extend(self.get_tech_path(req))
                path.append(req)

        # Remove duplicates while preserving order
        return list(dict.fromkeys(path))

    def get_race_specific_abilities(self) -> List[str]:
        """Get all race-specific abilities and mechanics."""
        return list(self.mechanics.keys())

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "race_type": self.race_type.value,
            "name": self.name,
            "description": self.description,
            "units": self.units,
            "buildings": self.buildings,
            "upgrades": self.upgrades,
            "mechanics": self.mechanics,
            "tech_tree": self.tech_tree
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SC2RaceInfo':
        """Create from dictionary."""
        return cls(
            race_type=RaceType(data["race_type"]),
            name=data["name"],
            description=data.get("description"),
            units=data.get("units", {}),
            buildings=data.get("buildings", {}),
            upgrades=data.get("upgrades", {}),
            mechanics=data.get("mechanics", {}),
            tech_tree=data.get("tech_tree", {})
        )

    def __str__(self) -> str:
        """String representation."""
        return f"{self.name} ({self.race_type.value})"

    def __repr__(self) -> str:
        """Detailed string representation."""
        return f"SC2RaceInfo(race_type={self.race_type}, name='{self.name}')"


# Predefined race information
PROTOSS_RACE_INFO = SC2RaceInfo(
    race_type=RaceType.PROTOSS,
    name="Protoss",
    description="The Protoss are a highly advanced alien race with powerful psionic abilities."
)

TERRAN_RACE_INFO = SC2RaceInfo(
    race_type=RaceType.TERRAN,
    name="Terran",
    description="The Terran are a human faction with versatile units and strong defensive capabilities."
)

ZERG_RACE_INFO = SC2RaceInfo(
    race_type=RaceType.ZERG,
    name="Zerg",
    description="The Zerg are a swarm-based alien race that overwhelms enemies with numbers."
)

# Race info mapping
RACE_INFO_MAP = {
    RaceType.PROTOSS: PROTOSS_RACE_INFO,
    RaceType.TERRAN: TERRAN_RACE_INFO,
    RaceType.ZERG: ZERG_RACE_INFO
}
