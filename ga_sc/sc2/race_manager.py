"""
Race manager for centralized access to StarCraft 2 race information.
"""

from typing import Dict, List, Optional, Any
from ga_sc.sc2.race_types import RaceType
from ga_sc.sc2.race_info import SC2RaceInfo, RACE_INFO_MAP
from ga_sc.sc2.race import SC2Race
from ga_sc.sc2.race_data import RACE_DATA


class RaceManager:
    """
    Centralized manager for StarCraft 2 race information.

    Provides access to race data, tech trees, and race-specific mechanics.
    """

    def __init__(self):
        """Initialize the race manager."""
        self._races: Dict[RaceType, SC2Race] = {}
        self._race_infos: Dict[RaceType, SC2RaceInfo] = {}
        self._initialize_races()

    def _initialize_races(self):
        """Initialize all race instances."""
        for race_type in RaceType:
            self._races[race_type] = SC2Race(
                race_type=race_type, name=race_type.value)
            self._race_infos[race_type] = SC2RaceInfo(
                race_type=race_type, name=race_type.value)

    def get_race(self, race_type: RaceType) -> SC2Race:
        """Get a race instance by type."""
        return self._races[race_type]

    def get_race_info(self, race_type: RaceType) -> SC2RaceInfo:
        """Get race info by type."""
        return self._race_infos[race_type]

    def get_all_races(self) -> Dict[RaceType, SC2Race]:
        """Get all race instances."""
        return self._races.copy()

    def get_all_race_infos(self) -> Dict[RaceType, SC2RaceInfo]:
        """Get all race info instances."""
        return self._race_infos.copy()

    def get_race_by_name(self, race_name: str) -> Optional[SC2Race]:
        """Get a race instance by name."""
        for race_type, race in self._races.items():
            if race.name == race_name:
                return race
        return None

    def get_race_info_by_name(self, race_name: str) -> Optional[SC2RaceInfo]:
        """Get race info by name."""
        for race_type, race_info in self._race_infos.items():
            if race_info.name == race_name:
                return race_info
        return None

    def get_units_for_race(self, race_type: RaceType) -> Dict[str, Any]:
        """Get all units for a specific race."""
        race = self.get_race(race_type)
        return race.get_units()

    def get_buildings_for_race(self, race_type: RaceType) -> Dict[str, Any]:
        """Get all buildings for a specific race."""
        race = self.get_race(race_type)
        return race.get_buildings()

    def get_mechanics_for_race(self, race_type: RaceType) -> Dict[str, Any]:
        """Get race-specific mechanics for a specific race."""
        race = self.get_race(race_type)
        return race.get_mechanics()

    def get_tech_tree_for_race(self, race_type: RaceType) -> Dict[str, List[str]]:
        """Get the tech tree for a specific race."""
        race = self.get_race(race_type)
        return race.get_tech_tree()

    def get_unit(self, race_type: RaceType, unit_name: str) -> Optional[Any]:
        """Get a specific unit for a race."""
        race = self.get_race(race_type)
        return race.get_unit(unit_name)

    def get_building(self, race_type: RaceType, building_name: str) -> Optional[Any]:
        """Get a specific building for a race."""
        race = self.get_race(race_type)
        return race.get_building(building_name)

    def get_mechanic(self, race_type: RaceType, mechanic_name: str) -> Optional[Any]:
        """Get a specific mechanic for a race."""
        race = self.get_race(race_type)
        return race.get_mechanic(mechanic_name)

    def can_build_unit(self, race_type: RaceType, unit_name: str, available_buildings: List[str]) -> bool:
        """Check if a unit can be built for a specific race."""
        race = self.get_race(race_type)
        return race.can_build_unit(unit_name, available_buildings)

    def can_build_building(self, race_type: RaceType, building_name: str, available_buildings: List[str]) -> bool:
        """Check if a building can be built for a specific race."""
        race = self.get_race(race_type)
        return race.can_build_building(building_name, available_buildings)

    def get_tech_path(self, race_type: RaceType, target_unit: str) -> List[str]:
        """Get the tech path required to build a specific unit for a race."""
        race = self.get_race(race_type)
        return race.get_tech_path(target_unit)

    def get_worker_units(self, race_type: RaceType) -> List[str]:
        """Get all worker units for a specific race."""
        race = self.get_race(race_type)
        return race.get_worker_units()

    def get_combat_units(self, race_type: RaceType) -> List[str]:
        """Get all combat units for a specific race."""
        race = self.get_race(race_type)
        return race.get_combat_units()

    def get_support_units(self, race_type: RaceType) -> List[str]:
        """Get all support units for a specific race."""
        race = self.get_race(race_type)
        return race.get_support_units()

    def get_production_buildings(self, race_type: RaceType) -> List[str]:
        """Get all production buildings for a specific race."""
        race = self.get_race(race_type)
        return race.get_production_buildings()

    def get_research_buildings(self, race_type: RaceType) -> List[str]:
        """Get all research buildings for a specific race."""
        race = self.get_race(race_type)
        return race.get_research_buildings()

    def get_units_produced_by(self, race_type: RaceType, building_name: str) -> List[str]:
        """Get all units produced by a specific building for a race."""
        race = self.get_race(race_type)
        return race.get_units_produced_by(building_name)

    def get_upgrades_researched_by(self, race_type: RaceType, building_name: str) -> List[str]:
        """Get all upgrades researched by a specific building for a race."""
        race = self.get_race(race_type)
        return race.get_upgrades_researched_by(building_name)

    def get_race_specific_abilities(self, race_type: RaceType) -> List[str]:
        """Get all race-specific abilities for a specific race."""
        race = self.get_race(race_type)
        return race.get_race_specific_abilities()

    def validate_build_order(self, race_type: RaceType, build_order: List[str]) -> Dict[str, Any]:
        """
        Validate a build order for a specific race.

        Args:
            race_type: The race type
            build_order: List of unit/building names in build order

        Returns:
            Dict with validation results including errors and warnings
        """
        race = self.get_race(race_type)
        available_buildings = []
        errors = []
        warnings = []

        for item in build_order:
            # Check if it's a building
            if item in race.get_buildings():
                if not race.can_build_building(item, available_buildings):
                    errors.append(
                        f"Cannot build {item} - missing requirements")
                else:
                    available_buildings.append(item)

            # Check if it's a unit
            elif item in race.get_units():
                if not race.can_build_unit(item, available_buildings):
                    errors.append(
                        f"Cannot build {item} - missing requirements")

            # Unknown item
            else:
                warnings.append(f"Unknown item: {item}")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "available_buildings": available_buildings
        }

    def get_optimal_build_path(self, race_type: RaceType, target_units: List[str]) -> List[str]:
        """
        Get the optimal build path to reach target units.

        Args:
            race_type: The race type
            target_units: List of target unit names

        Returns:
            List of buildings/units in optimal order
        """
        race = self.get_race(race_type)
        required_buildings = set()

        # Get all required buildings for target units
        for unit_name in target_units:
            if unit_name in race.get_units():
                requirements = race.get_unit_requirements(unit_name)
                for req in requirements:
                    required_buildings.add(req)
                    # Add requirements for required buildings
                    building_reqs = race.get_building_requirements(req)
                    required_buildings.update(building_reqs)

        # Convert to list and sort by tech tree dependencies
        building_list = list(required_buildings)
        sorted_buildings = []

        # Simple topological sort (can be improved)
        while building_list:
            for building in building_list[:]:
                requirements = race.get_building_requirements(building)
                if all(req in sorted_buildings for req in requirements):
                    sorted_buildings.append(building)
                    building_list.remove(building)
                    break
            else:
                # If no building can be added, add remaining buildings
                sorted_buildings.extend(building_list)
                break

        return sorted_buildings

    def get_race_comparison(self) -> Dict[str, Any]:
        """
        Get a comparison of all races.

        Returns:
            Dict with race comparison data
        """
        comparison = {}

        for race_type in RaceType:
            race = self.get_race(race_type)
            comparison[race_type.value] = {
                "units_count": len(race.get_units()),
                "buildings_count": len(race.get_buildings()),
                "mechanics_count": len(race.get_mechanics()),
                "worker_units": race.get_worker_units(),
                "combat_units": race.get_combat_units(),
                "support_units": race.get_support_units(),
                "production_buildings": race.get_production_buildings(),
                "research_buildings": race.get_research_buildings(),
                "race_specific_abilities": race.get_race_specific_abilities()
            }

        return comparison


# Global race manager instance
race_manager = RaceManager()
