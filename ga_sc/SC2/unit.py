"""
SC2Unit class for representing StarCraft 2 units.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class UnitType(Enum):
    """Enumeration of StarCraft 2 unit types."""
    WORKER = "Worker"
    COMBAT = "Combat"
    SUPPORT = "Support"
    TRANSPORT = "Transport"
    SPECIAL = "Special"


@dataclass
class SC2Unit:
    """
    Represents a StarCraft 2 unit with its properties and capabilities.

    This corresponds to the C++ SC2Unit class.
    """

    name: str
    unit_type: UnitType
    race: str
    mineral_cost: int = 0
    gas_cost: int = 0
    build_time: float = 0.0
    supply_cost: int = 0
    hp: int = 0
    armor: int = 0
    damage: int = 0
    range: float = 0.0
    speed: float = 0.0
    requirements: List[str] = field(default_factory=list)
    abilities: List[str] = field(default_factory=list)
    description: Optional[str] = None

    def __post_init__(self):
        """Initialize the unit after creation."""
        if self.description is None:
            self.description = f"StarCraft II {self.name} unit"

    def get_name(self) -> str:
        """Get the unit name."""
        return self.name

    def get_unit_type(self) -> UnitType:
        """Get the unit type."""
        return self.unit_type

    def get_race(self) -> str:
        """Get the unit's race."""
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

    def get_supply_cost(self) -> int:
        """Get the supply cost."""
        return self.supply_cost

    def get_hp(self) -> int:
        """Get the hit points."""
        return self.hp

    def get_armor(self) -> int:
        """Get the armor value."""
        return self.armor

    def get_damage(self) -> int:
        """Get the damage value."""
        return self.damage

    def get_range(self) -> float:
        """Get the attack range."""
        return self.range

    def get_speed(self) -> float:
        """Get the movement speed."""
        return self.speed

    def get_requirements(self) -> List[str]:
        """Get the building requirements."""
        return self.requirements.copy()

    def get_abilities(self) -> List[str]:
        """Get the unit abilities."""
        return self.abilities.copy()

    def get_description(self) -> str:
        """Get the unit description."""
        return self.description

    def get_total_cost(self) -> int:
        """Get the total resource cost (minerals + gas)."""
        return self.mineral_cost + self.gas_cost

    def can_build(self, available_buildings: List[str]) -> bool:
        """Check if this unit can be built with the available buildings."""
        return all(req in available_buildings for req in self.requirements)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "name": self.name,
            "unit_type": self.unit_type.value,
            "race": self.race,
            "mineral_cost": self.mineral_cost,
            "gas_cost": self.gas_cost,
            "build_time": self.build_time,
            "supply_cost": self.supply_cost,
            "hp": self.hp,
            "armor": self.armor,
            "damage": self.damage,
            "range": self.range,
            "speed": self.speed,
            "requirements": self.requirements,
            "abilities": self.abilities,
            "description": self.description
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SC2Unit':
        """Create from dictionary."""
        return cls(
            name=data["name"],
            unit_type=UnitType(data["unit_type"]),
            race=data["race"],
            mineral_cost=data.get("mineral_cost", 0),
            gas_cost=data.get("gas_cost", 0),
            build_time=data.get("build_time", 0.0),
            supply_cost=data.get("supply_cost", 0),
            hp=data.get("hp", 0),
            armor=data.get("armor", 0),
            damage=data.get("damage", 0),
            range=data.get("range", 0.0),
            speed=data.get("speed", 0.0),
            requirements=data.get("requirements", []),
            abilities=data.get("abilities", []),
            description=data.get("description")
        )

    def __str__(self) -> str:
        """String representation."""
        return f"{self.name} ({self.race})"

    def __repr__(self) -> str:
        """Detailed string representation."""
        return f"SC2Unit(name='{self.name}', race='{self.race}', type={self.unit_type})" 