"""
StarCraft 2 game state representation.

This module provides the SC2State class which represents the complete
state of a StarCraft 2 game, including resources, buildings, units,
research, and supply.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from enum import IntEnum
import heapq

from .enums import SC2Race
from .defines import (
    SC2BuildingFlags, SC2UnitFlags, SC2ResearchFlags,
    SC2BuildingStatusFlags, SC2UnitStatusFlags
)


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

        self._initialize_arrays()

    def _initialize_arrays(self) -> None:
        """Initialize arrays based on race data."""
        # Initialize building arrays
        building_count = len(self.race_data.buildings)
        self.building_under_construction = [0] * building_count
        self.building_morphing = [0] * building_count
        self.buildings = [BuildingStateList(
            building) for building in self.race_data.buildings]

        # Initialize unit arrays
        unit_count = len(self.race_data.units)
        self.unit_under_construction = [0] * unit_count
        self.units = [UnitStateList(unit) for unit in self.race_data.units]

        # Initialize research arrays
        research_count = len(self.race_data.research)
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
        """Add initial buildings based on race data."""
        for i, building in enumerate(self.race_data.buildings):
            if building.get_game_start_count() > 0:
                building_state_list = self.buildings[i]
                self.building_under_construction_flags |= (1 << i)
                self.building_completed_flags |= (1 << i)

                for j in range(building.get_game_start_count()):
                    building_state = BuildingState(
                        building_type_id=i,
                        building_id=len(self.all_buildings),
                        larvae_count=building.get_game_start_larvae_count(),
                        production_boost=building.get_game_start_production_boost()
                    )

                    self.total_larvae_count += building.get_game_start_larvae_count()

                    if building.get_larvae_spawn_time() > 0.0:
                        self.larvae_spawning_buildings.append(building_state)
                        if building_state.larvae_count < building.get_max_larvae_spawning_count():
                            # Add larvae spawn event
                            pass  # TODO: Implement event creation

                    building_state.status = (
                        building.get_initial_status() | building.get_game_start_status())

                    # Add status duration events
                    for k, status in enumerate(building.get_game_start_status_list()):
                        duration = building.get_game_start_status_durations()[
                            k]
                        if duration > 0.0:
                            # Add status lapse event
                            pass  # TODO: Implement event creation

                    for k, status in enumerate(building.get_initial_status_list()):
                        duration = building.get_initial_status_durations()[k]
                        if duration > 0.0:
                            # Add status lapse event
                            pass  # TODO: Implement event creation

                    self.all_buildings.append(building_state)

                    if building.get_energy_recharge_rate() > 0:
                        building_state.max_energy_time = self.time + (
                            building.get_max_energy() - building.get_starting_energy()
                        ) / building.get_energy_recharge_rate()

                    building_state_list.append(building_state)

                if building.is_base():
                    self.base_count += building.get_game_start_count()
                if building.is_geyser_building():
                    self.geyser_count += building.get_game_start_count()
                self.supply_cap += building.get_provided_supply() * building.get_game_start_count()

    def _add_initial_units(self, events: List[Any]) -> None:
        """Add initial units based on race data."""
        for i, unit in enumerate(self.race_data.units):
            if unit.get_game_start_count() > 0:
                unit_state_list = self.units[i]
                self.unit_under_construction_flags |= (1 << i)
                self.unit_completed_flags |= (1 << i)

                for j in range(unit.get_game_start_count()):
                    unit_state = UnitState(
                        unit_type_id=i,
                        unit_id=len(self.all_units)
                    )

                    self.all_units.append(unit_state)
                    self.bonus_mineral_income_rate += unit_state_list.unit_data.get_mineral_income_rate()

                    if unit_state_list.unit_data.get_energy_recharge_rate() > 0:
                        unit_state.max_energy_time = self.time + (
                            unit_state_list.unit_data.get_max_energy(
                            ) - unit_state_list.unit_data.get_starting_energy()
                        ) / unit_state_list.unit_data.get_energy_recharge_rate()

                    unit_state_list.append(unit_state)

                if unit.is_worker():
                    self.worker_count += unit.get_game_start_count()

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
