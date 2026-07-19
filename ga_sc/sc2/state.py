"""
StarCraft 2 game state representation.

This module provides the SC2State class which represents the complete
state of a StarCraft 2 game, including resources, buildings, units,
research, and supply.
"""

from ga_sc.sc2.data_wrappers import wrap_unit_data, wrap_building_data, wrap_research_data
from ga_sc.sc2.defines import (
    SC2BuildingFlags, SC2UnitFlags, SC2ResearchFlags,
    SC2BuildingStatusFlags, SC2UnitStatusFlags
)
from ga_sc.sc2.enums import SC2Race
import heapq
from enum import IntEnum
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
print("Loading SC2 state module...")


@dataclass
class BuildingState:
    """Represents the state of a single building instance."""
    building_type_id: int
    building_id: int
    larvae_count: int = 0
    max_energy_time: float = 0.0
    larvae_delay_time: float = 0.0
    production_boost: float = 0.0
    status: SC2BuildingStatusFlags = 0


@dataclass
class UnitState:
    """Represents the state of a single unit instance."""
    unit_type_id: int
    unit_id: int
    max_energy_time: float = 0.0
    status: SC2UnitStatusFlags = 0


class BuildingStateList:
    """Manages a list of building states of the same type."""

    def __init__(self, building_data: Any):
        self.building_data = building_data
        self.building_list: List[BuildingState] = []

    def __len__(self) -> int:
        return len(self.building_list)

    def __getitem__(self, index: int) -> BuildingState:
        return self.building_list[index]

    def append(self, building_state: BuildingState) -> None:
        self.building_list.append(building_state)

    def clear(self) -> None:
        self.building_list.clear()

    def calculate_energy(self, index: int, time: float) -> float:
        """Calculate current energy for building at given index."""
        if index >= len(self.building_list):
            return 0.0

        building_state = self.building_list[index]
        if building_state.max_energy_time <= time:
            return self.building_data.get_max_energy()

        energy_rate = self.building_data.get_energy_recharge_rate()
        if energy_rate <= 0:
            return 0.0

        return self.building_data.get_max_energy() - (building_state.max_energy_time - time) * energy_rate

    def use_energy(self, index: int, energy: float, time: float) -> None:
        """Use energy from building at given index."""
        if index >= len(self.building_list):
            return

        building_state = self.building_list[index]
        current_energy = self.calculate_energy(index, time)
        remaining_energy = max(0.0, current_energy - energy)

        energy_rate = self.building_data.get_energy_recharge_rate()
        if energy_rate > 0:
            building_state.max_energy_time = time + \
                (self.building_data.get_max_energy() -
                 remaining_energy) / energy_rate


class UnitStateList:
    """Manages a list of unit states of the same type."""

    def __init__(self, unit_data: Any):
        self.unit_data = unit_data
        self.unit_list: List[UnitState] = []

    def __len__(self) -> int:
        return len(self.unit_list)

    def __getitem__(self, index: int) -> UnitState:
        return self.unit_list[index]

    def append(self, unit_state: UnitState) -> None:
        self.unit_list.append(unit_state)

    def clear(self) -> None:
        self.unit_list.clear()

    def calculate_energy(self, index: int, time: float) -> float:
        """Calculate current energy for unit at given index."""
        if index >= len(self.unit_list):
            return 0.0

        unit_state = self.unit_list[index]
        if unit_state.max_energy_time <= time:
            return self.unit_data.get_max_energy()

        energy_rate = self.unit_data.get_energy_recharge_rate()
        if energy_rate <= 0:
            return 0.0

        return self.unit_data.get_max_energy() - (unit_state.max_energy_time - time) * energy_rate

    def use_energy(self, index: int, energy: float, time: float) -> None:
        """Use energy from unit at given index."""
        if index >= len(self.unit_list):
            return

        unit_state = self.unit_list[index]
        current_energy = self.calculate_energy(index, time)
        remaining_energy = max(0.0, current_energy - energy)

        energy_rate = self.unit_data.get_energy_recharge_rate()
        if energy_rate > 0:
            unit_state.max_energy_time = time + \
                (self.unit_data.get_max_energy() - remaining_energy) / energy_rate


class SC2State:
    print("SC2State class definition loaded")
    """
    Represents the complete state of a StarCraft 2 game.

    This class tracks all game elements including:
    - Resources (minerals, gas)
    - Buildings and their states
    - Units and their states  
    - Research progress
    - Supply counts
    - Worker assignments
    """

    def __init__(self, race: SC2Race, race_data: Any):
        """
        Initialize a new SC2 game state.

        Args:
            race: The race being played
            race_data: Race-specific data and definitions
        """
        print("SC2State.__init__ called")
        print(f"Debug: race = {race}")
        print(f"Debug: race_data type = {type(race_data)}")
        print(f"Debug: race_data = {race_data}")

        self.race = race
        self.race_data = race_data

        # Time tracking
        self.time = 0.0

        # Resources
        self.minerals = 0.0
        self.gas = 0.0
        self.minerals_mined = 0.0
        self.gas_mined = 0.0

        # Income rates
        self.bonus_mineral_income_rate = 0.0  # MULEs
        self.mineral_income_rate = 0.0
        self.gas_income_rate = 0.0

        # Buildings
        self.base_count = 0
        self.geyser_count = 0
        self.bases_under_construction = 0
        self.geysers_under_construction = 0
        self.building_completed_flags: SC2BuildingFlags = 0
        self.building_under_construction_flags: SC2BuildingFlags = 0
        self.building_under_construction: List[int] = []
        self.building_morphing: List[int] = []
        self.buildings: List[BuildingStateList] = []
        self.all_buildings: List[Optional[BuildingState]] = [
            None]  # Index 0 reserved
        self.larvae_spawning_buildings: List[BuildingState] = []

        # Units
        self.total_larvae_count = 0
        self.worker_count = 0
        self.workers_on_minerals = 0
        self.workers_on_gas = 0
        self.workers_moving_to_minerals = 0
        self.workers_moving_to_gas = 0
        self.unit_completed_flags: SC2UnitFlags = 0
        self.unit_under_construction_flags: SC2UnitFlags = 0
        self.unit_under_construction: List[int] = []
        self.units: List[UnitStateList] = []
        self.all_units: List[Optional[UnitState]] = [None]  # Index 0 reserved

        # Research
        self.research_completed_flags: SC2ResearchFlags = 0
        self.research_under_construction_flags: SC2ResearchFlags = 0
        self.research_completed: List[bool] = []
        self.research_under_construction: List[bool] = []

        # Supply
        self.supply = 0
        self.supply_cap = 0
        self.supply_cap_under_construction = 0

        # Initialize basic arrays
        self.buildings = []
        self.units = []
        self.research_completed = []
        self.research_under_construction = []

        self._initialize_arrays()
        # Set up initial state with starting resources and units
        self._add_initial_buildings([])  # Empty events list
        self._add_initial_units([])      # Empty events list
        self._set_initial_minerals()
        self._start_mining()

    def _initialize_arrays(self) -> None:
        """Initialize arrays based on race data."""
        # Initialize building arrays
        building_count = len(self.race_data['buildings'])
        self.building_under_construction = [0] * building_count
        self.building_morphing = [0] * building_count

        building_values = list(self.race_data['buildings'].values())
        self.buildings = [BuildingStateList(wrap_building_data(
            building)) for building in building_values]

        # Initialize unit arrays
        unit_count = len(self.race_data['units'])
        self.unit_under_construction = [0] * unit_count
        self.units = [UnitStateList(wrap_unit_data(unit))
                      for unit in self.race_data['units'].values()]

        # Initialize research arrays
        research_data = self.race_data.get('research', {})
        research_count = len(research_data)
        self.research_completed = [False] * research_count
        self.research_under_construction = [False] * research_count

    def set_initial_state(self, events: List[Any]) -> None:
        """
        Set the initial game state with starting buildings and units.

        Args:
            events: List to add initial events to
        """
        self._reset_state()
        self._add_initial_buildings(events)
        self._add_initial_units(events)
        self._set_initial_minerals()
        self._start_mining()

    def _reset_state(self) -> None:
        """Reset all state variables to initial values."""
        self.time = 0.0
        self.minerals = 0.0
        self.gas = 0.0
        self.minerals_mined = 0.0
        self.gas_mined = 0.0
        self.bonus_mineral_income_rate = 0.0
        self.mineral_income_rate = 0.0
        self.gas_income_rate = 0.0

        self.base_count = 0
        self.geyser_count = 0
        self.bases_under_construction = 0
        self.geysers_under_construction = 0
        self.building_completed_flags = 0
        self.building_under_construction_flags = 0

        for i in range(len(self.building_under_construction)):
            self.building_under_construction[i] = 0
        for i in range(len(self.building_morphing)):
            self.building_morphing[i] = 0
        for building_list in self.buildings:
            building_list.clear()

        self.all_buildings = [None]  # Index 0 reserved

        self.worker_count = 0
        self.workers_on_minerals = 0
        self.workers_on_gas = 0
        self.workers_moving_to_minerals = 0
        self.workers_moving_to_gas = 0
        self.unit_completed_flags = 0
        self.unit_under_construction_flags = 0

        for i in range(len(self.unit_under_construction)):
            self.unit_under_construction[i] = 0
        for unit_list in self.units:
            unit_list.clear()

        self.all_units = [None]  # Index 0 reserved

        self.research_completed_flags = 0
        self.research_under_construction_flags = 0
        for i in range(len(self.research_under_construction)):
            self.research_under_construction[i] = False
        for i in range(len(self.research_completed)):
            self.research_completed[i] = False

        self.supply = 0
        self.supply_cap = 0
        self.supply_cap_under_construction = 0

    def _add_initial_buildings(self, events: List[Any]) -> None:
        print("DEBUG: _add_initial_buildings called")
        print(
            f"DEBUG: race_data['buildings'] type: {type(self.race_data['buildings'])}")
        buildings_values = list(self.race_data['buildings'].values())
        print(f"DEBUG: buildings_values type: {type(buildings_values)}")
        print(
            f"DEBUG: first building type: {type(buildings_values[0]) if buildings_values else 'None'}")
        for i, building in enumerate(buildings_values):
            print(f"DEBUG: building {i} type: {type(building)}")
            game_start_count = building.get("game_start_count", 0)

            if game_start_count > 0:
                if i < len(self.buildings):
                    building_state_list = self.buildings[i]
                    self.building_under_construction_flags |= (1 << i)
                    self.building_completed_flags |= (1 << i)

                    for j in range(game_start_count):
                        building_state = BuildingState(
                            building_type_id=i,
                            building_id=len(self.all_buildings),
                            larvae_count=0,  # Protoss doesn't use larvae
                            production_boost=0.0
                        )

                        self.total_larvae_count += 0  # Protoss doesn't use larvae
                        building_state.status = 0  # Default status
                        self.all_buildings.append(building_state)
                        building_state_list.append(building_state)

                    # Check if it's a base building
                    is_base = building.get("name", "") in [
                        "Nexus", "Command Center", "Hatchery"]

                    if is_base:
                        self.base_count += game_start_count

                    # Add supply
                    provided_supply = building.get("provided_supply", 0)
                    self.supply_cap += provided_supply * game_start_count

    def _add_initial_units(self, events: List[Any]) -> None:
        """Add initial units based on race data."""
        # Set initial minerals first
        self.minerals = 50.0

        for i, unit in enumerate(self.race_data['units'].values()):
            game_start_count = unit.get("game_start_count", 0)

            if game_start_count > 0:
                unit_state_list = self.units[i]
                self.unit_under_construction_flags |= (1 << i)
                self.unit_completed_flags |= (1 << i)

                for j in range(game_start_count):
                    unit_state = UnitState(
                        unit_type_id=i,
                        unit_id=len(self.all_units)
                    )

                    self.all_units.append(unit_state)

                    # Add mineral income rate
                    mineral_income_rate = unit_state_list.unit_data.get_mineral_income_rate()

                    self.bonus_mineral_income_rate += mineral_income_rate

                    unit_state_list.append(unit_state)

                # Check if it's a worker (Probe, SCV, Drone)
                worker_units = ["Probe", "SCV", "Drone"]
                unit_name = unit.get('name', '')
                is_worker = unit.get(
                    "is_worker", False) or unit_name in worker_units

                if is_worker:
                    self.worker_count += game_start_count

        self.supply_cap_under_construction = self.supply_cap

    def _set_initial_minerals(self) -> None:
        """Set initial minerals for the game."""
        self.minerals = 50.0

    def _start_mining(self) -> None:
        """Start resource mining with initial workers."""
        self.workers_on_minerals = self.worker_count
        self.workers_on_gas = 0
        self.workers_moving_to_minerals = 0
        self.workers_moving_to_gas = 0

        self._recalculate_mineral_income_rate()
        self._recalculate_gas_income_rate()

    def _recalculate_mineral_income_rate(self) -> None:
        """Recalculate mineral income rate based on current workers."""
        self.mineral_income_rate = self.workers_on_minerals * \
            0.9  # Base mineral rate per worker

    def _recalculate_gas_income_rate(self) -> None:
        """Recalculate gas income rate based on current workers."""
        self.gas_income_rate = self.workers_on_gas * 0.7  # Base gas rate per worker

    def progress_time(self, duration: float) -> None:
        """
        Progress the game time and update resources.

        Args:
            duration: Time duration to progress
        """
        self.time += duration

        # Update resources based on income rates
        mineral_income = (self.mineral_income_rate +
                          self.bonus_mineral_income_rate) * duration
        gas_income = self.gas_income_rate * duration

        self.minerals += mineral_income
        self.gas += gas_income
        self.minerals_mined += mineral_income
        self.gas_mined += gas_income

    def get_race_string(self) -> str:
        """Get string representation of the race."""
        from .enums import race_to_string
        return race_to_string(self.race)

    def reset(self) -> None:
        """Reset the state to initial values."""
        self._reset_state()
        # Set up initial state with starting resources and units
        self._add_initial_buildings([])  # Empty events list
        self._add_initial_units([])      # Empty events list
        self._set_initial_minerals()
        self._start_mining()

    def update_income_rates(self) -> None:
        """Update income rates based on current workers."""
        # Base mineral income rate per worker (approximately 1 mineral per second)
        mineral_per_worker = 1.0

        # Update mineral income rate based on workers on minerals
        self.mineral_income_rate = self.workers_on_minerals * mineral_per_worker

        # Base gas income rate per worker (approximately 0.5 gas per second)
        gas_per_worker = 0.5

        # Update gas income rate based on workers on gas
        self.gas_income_rate = self.workers_on_gas * gas_per_worker

    def add_worker_to_minerals(self, count: int = 1) -> None:
        """Add workers to mineral collection."""
        self.workers_on_minerals += count
        self.update_income_rates()

    def add_worker_to_gas(self, count: int = 1) -> None:
        """Add workers to gas collection."""
        self.workers_on_gas += count
        self.update_income_rates()

    def _add_building(self, building_name: str, count: int) -> None:
        """Add a building to the state."""
        # Find the building index
        building_index = None
        for i, building_data in enumerate(self.race_data['buildings'].values()):
            if building_data.get('name') == building_name:
                building_index = i
                break

        if building_index is not None:
            # Set the building as completed
            self.building_completed_flags |= (1 << building_index)

            # Add building instances to the building list
            for _ in range(count):
                building_state = BuildingState(
                    building_type_id=building_index,
                    building_id=len(self.all_buildings),
                    status=1  # Completed
                )
                self.buildings[building_index].append(building_state)
                self.all_buildings.append(building_state)

    def _add_unit(self, unit_name: str, count: int) -> None:
        """Add a unit to the state."""
        # Find the unit index
        unit_index = None
        for i, unit_data in enumerate(self.race_data['units'].values()):
            if unit_data.get('name') == unit_name:
                unit_index = i
                break

        if unit_index is not None:
            # Set the unit as completed
            self.unit_completed_flags |= (1 << unit_index)

            # Add unit instances to the unit list
            for _ in range(count):
                unit_state = UnitState(
                    unit_type_id=unit_index,
                    unit_id=len(self.all_units),
                    status=1  # Completed
                )
                self.units[unit_index].append(unit_state)
                self.all_units.append(unit_state)


if __name__ == "__main__":
    from ga_sc.sc2.enums import SC2Race
    from ga_sc.sc2.race_types import RaceType
    from ga_sc.sc2.race_data import RACE_DATA
    
    print("Running SC2State module directly!!!!!!!!!!!!!!!!!!!!!!")
    
    # Use the procedural race data generation like the full app
    race_data = RACE_DATA[RaceType.PROTOSS]
    print(f"Loaded race data for {RaceType.PROTOSS}")
    print(f"Units: {len(race_data['units'])} units")
    print(f"Buildings: {len(race_data['buildings'])} buildings")
    print(f"Mechanics: {len(race_data['mechanics'])} mechanics")
    print(f"Tech tree: {len(race_data['tech_tree'])} entries")
    
    state = SC2State(SC2Race.PROTOSS, race_data)
    print("SC2State created successfully!")
