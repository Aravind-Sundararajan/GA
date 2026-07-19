"""
Data wrapper classes for unified API interface.

These classes provide a consistent interface for unit and building data,
regardless of whether the underlying data comes from dictionaries or objects.
"""

from typing import Dict, Any, Optional


class UnitDataWrapper:
    """Wrapper for unit data that provides a consistent interface."""
    
    def __init__(self, unit_data: Dict[str, Any]):
        self.unit_data = unit_data
    
    def get_max_energy(self) -> float:
        """Get maximum energy for the unit."""
        return self.unit_data.get("max_energy", 0.0)
    
    def get_energy_recharge_rate(self) -> float:
        """Get energy recharge rate for the unit."""
        return self.unit_data.get("energy_recharge_rate", 0.0)
    
    def get_mineral_cost(self) -> int:
        """Get mineral cost for the unit."""
        return self.unit_data.get("mineral_cost", 0)
    
    def get_gas_cost(self) -> int:
        """Get gas cost for the unit."""
        return self.unit_data.get("gas_cost", 0)
    
    def get_build_time(self) -> float:
        """Get build time for the unit."""
        return self.unit_data.get("build_time", 0.0)
    
    def get_supply_cost(self) -> int:
        """Get supply cost for the unit."""
        return self.unit_data.get("supply", 0)
    
    def get_name(self) -> str:
        """Get unit name."""
        return self.unit_data.get("name", "")
    
    def get_requirements(self) -> list:
        """Get unit requirements."""
        return self.unit_data.get("requirements", [])
    
    def is_worker(self) -> bool:
        """Check if unit is a worker."""
        return self.unit_data.get("is_worker", False)
    
    def get_mineral_income_rate(self) -> float:
        """Get mineral income rate for the unit."""
        return self.unit_data.get("mineral_income_rate", 0.0)
    
    def get_game_start_count(self) -> int:
        """Get game start count for the unit."""
        return self.unit_data.get("game_start_count", 0)


class BuildingDataWrapper:
    """Wrapper for building data that provides a consistent interface."""
    
    def __init__(self, building_data: Dict[str, Any]):
        self.building_data = building_data
    
    def get_max_energy(self) -> float:
        """Get maximum energy for the building."""
        return self.building_data.get("max_energy", 0.0)
    
    def get_energy_recharge_rate(self) -> float:
        """Get energy recharge rate for the building."""
        return self.building_data.get("energy_recharge_rate", 0.0)
    
    def get_mineral_cost(self) -> int:
        """Get mineral cost for the building."""
        return self.building_data.get("mineral_cost", 0)
    
    def get_gas_cost(self) -> int:
        """Get gas cost for the building."""
        return self.building_data.get("gas_cost", 0)
    
    def get_build_time(self) -> float:
        """Get build time for the building."""
        return self.building_data.get("build_time", 0.0)
    
    def get_name(self) -> str:
        """Get building name."""
        return self.building_data.get("name", "")
    
    def get_requirements(self) -> list:
        """Get building requirements."""
        return self.building_data.get("requirements", [])
    
    def get_game_start_count(self) -> int:
        """Get game start count for the building."""
        return self.building_data.get("game_start_count", 0)
    
    def get_provided_supply(self) -> int:
        """Get supply provided by the building."""
        return self.building_data.get("provided_supply", 0)
    
    def can_produce(self) -> list:
        """Get units that can be produced by this building."""
        return self.building_data.get("can_produce", [])
    
    def can_research(self) -> list:
        """Get upgrades that can be researched by this building."""
        return self.building_data.get("can_research", [])


class ResearchDataWrapper:
    """Wrapper for research data that provides a consistent interface."""
    
    def __init__(self, research_data: Dict[str, Any]):
        self.research_data = research_data
    
    def get_mineral_cost(self) -> int:
        """Get mineral cost for the research."""
        return self.research_data.get("mineral_cost", 0)
    
    def get_gas_cost(self) -> int:
        """Get gas cost for the research."""
        return self.research_data.get("gas_cost", 0)
    
    def get_research_time(self) -> float:
        """Get research time for the upgrade."""
        return self.research_data.get("research_time", 0.0)
    
    def get_name(self) -> str:
        """Get research name."""
        return self.research_data.get("name", "")
    
    def get_requirements(self) -> list:
        """Get research requirements."""
        return self.research_data.get("requirements", [])


def wrap_unit_data(unit_data: Dict[str, Any]) -> UnitDataWrapper:
    """Wrap unit data dictionary in a UnitDataWrapper."""
    return UnitDataWrapper(unit_data)


def wrap_building_data(building_data: Dict[str, Any]) -> BuildingDataWrapper:
    """Wrap building data dictionary in a BuildingDataWrapper."""
    return BuildingDataWrapper(building_data)


def wrap_research_data(research_data: Dict[str, Any]) -> ResearchDataWrapper:
    """Wrap research data dictionary in a ResearchDataWrapper."""
    return ResearchDataWrapper(research_data) 