"""
SC2Building class for representing StarCraft 2 buildings.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class BuildingType(Enum):
    """Enumeration of StarCraft 2 building types."""
    COMMAND_CENTER = "Command Center"
    PRODUCTION = "Production"
    TECH = "Tech"
    DEFENSE = "Defense"
    ECONOMY = "Economy"
    SPECIAL = "Special"


@dataclass
class SC2Building:
    """
    Represents a StarCraft 2 building with its properties and capabilities.

    This corresponds to the C++ SC2Building class.
    """

    name: str
    building_type: BuildingType
    race: str
    mineral_cost: int = 0
    gas_cost: int = 0
    build_time: float = 0.0
    hp: int = 0
    armor: int = 0
    requirements: List[str] = field(default_factory=list)
    can_produce: List[str] = field(default_factory=list)
    can_research: List[str] = field(default_factory=list)
    description: Optional[str] = None

    def __post_init__(self):
        """Initialize the building after creation."""
        if self.description is None:
            self.description = f"StarCraft II {self.name} building"

    def get_name(self) -> str:
        """Get the building name."""
        return self.name

    def get_building_type(self) -> BuildingType:
        """Get the building type."""
        return self.building_type

    def get_race(self) -> str:
        """Get the building's race."""
        return self.race

    def get_mineral_cost(self) -> int:
        """Get the mineral cost."""
        return self.mineral_cost

    def get_gas_cost(self) -> int:
        """Get the gas cost."""
        return self.gas_cost

    def get_build_time(self) -> float:
        """Get the build time in seconds."""
        return self.build_time

    def get_hp(self) -> int:
        """Get the hit points."""
        return self.hp

    def get_armor(self) -> int:
        """Get the armor value."""
        return self.armor

    def get_requirements(self) -> List[str]:
        """Get the building requirements."""
        return self.requirements.copy()

    def get_can_produce(self) -> List[str]:
        """Get the units this building can produce."""
        return self.can_produce.copy()

    def get_can_research(self) -> List[str]:
        """Get the upgrades this building can research."""
        return self.can_research.copy()

    def get_description(self) -> str:
        """Get the building description."""
        return self.description

    def get_total_cost(self) -> int:
        """Get the total resource cost (minerals + gas)."""
        return self.mineral_cost + self.gas_cost

    def can_build(self, available_buildings: List[str]) -> bool:
        """Check if this building can be built with the available buildings."""
        return all(req in available_buildings for req in self.requirements)

    def can_produce_unit(self, unit_name: str) -> bool:
        """Check if this building can produce a specific unit."""
        return unit_name in self.can_produce

    def can_research_upgrade(self, upgrade_name: str) -> bool:
        """Check if this building can research a specific upgrade."""
        return upgrade_name in self.can_research

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "name": self.name,
            "building_type": self.building_type.value,
            "race": self.race,
            "mineral_cost": self.mineral_cost,
            "gas_cost": self.gas_cost,
            "build_time": self.build_time,
            "hp": self.hp,
            "armor": self.armor,
            "requirements": self.requirements,
            "can_produce": self.can_produce,
            "can_research": self.can_research,
            "description": self.description
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SC2Building':
        """Create from dictionary."""
        return cls(
            name=data["name"],
            building_type=BuildingType(data["building_type"]),
            race=data["race"],
            mineral_cost=data.get("mineral_cost", 0),
            gas_cost=data.get("gas_cost", 0),
            build_time=data.get("build_time", 0.0),
            hp=data.get("hp", 0),
            armor=data.get("armor", 0),
            requirements=data.get("requirements", []),
            can_produce=data.get("can_produce", []),
            can_research=data.get("can_research", []),
            description=data.get("description")
        )

    def __str__(self) -> str:
        """String representation."""
        return f"{self.name} ({self.race})"

    def __repr__(self) -> str:
        """Detailed string representation."""
        return f"SC2Building(name='{self.name}', race='{self.race}', type={self.building_type})"
