"""
Tests for SC2State implementation.

This module tests the basic functionality of the SC2State class
and its related components.
"""

import unittest
from unittest.mock import Mock, MagicMock
from dataclasses import dataclass
from typing import List

from ga_sc.SC2.state import SC2State, BuildingState, UnitState, BuildingStateList, UnitStateList
from ga_sc.SC2.enums import SC2Race


@dataclass
class MockBuilding:
    """Mock building data for testing."""
    name: str
    game_start_count: int = 0
    game_start_larvae_count: int = 0
    game_start_production_boost: float = 0.0
    larvae_spawn_time: float = 0.0
    max_larvae_spawning_count: int = 0
    initial_status: int = 0
    game_start_status: int = 0
    game_start_status_list: List[int] = None
    game_start_status_durations: List[float] = None
    initial_status_list: List[int] = None
    initial_status_durations: List[float] = None
    energy_recharge_rate: float = 0.0
    max_energy: float = 0.0
    starting_energy: float = 0.0
    is_base_building: bool = False
    is_geyser_building_type: bool = False
    provided_supply: int = 0

    def __post_init__(self):
        if self.game_start_status_list is None:
            self.game_start_status_list = []
        if self.game_start_status_durations is None:
            self.game_start_status_durations = []
        if self.initial_status_list is None:
            self.initial_status_list = []
        if self.initial_status_durations is None:
            self.initial_status_durations = []

    def get_game_start_count(self) -> int:
        return self.game_start_count

    def get_game_start_larvae_count(self) -> int:
        return self.game_start_larvae_count

    def get_game_start_production_boost(self) -> float:
        return self.game_start_production_boost

    def get_larvae_spawn_time(self) -> float:
        return self.larvae_spawn_time

    def get_max_larvae_spawning_count(self) -> int:
        return self.max_larvae_spawning_count

    def get_initial_status(self) -> int:
        return self.initial_status

    def get_game_start_status(self) -> int:
        return self.game_start_status

    def get_game_start_status_list(self) -> List[int]:
        return self.game_start_status_list

    def get_game_start_status_durations(self) -> List[float]:
        return self.game_start_status_durations

    def get_initial_status_list(self) -> List[int]:
        return self.initial_status_list

    def get_initial_status_durations(self) -> List[float]:
        return self.initial_status_durations

    def get_energy_recharge_rate(self) -> float:
        return self.energy_recharge_rate

    def get_max_energy(self) -> float:
        return self.max_energy

    def get_starting_energy(self) -> float:
        return self.starting_energy

    def is_base(self) -> bool:
        return self.is_base_building

    def is_geyser_building(self) -> bool:
        return self.is_geyser_building_type

    def get_provided_supply(self) -> int:
        return self.provided_supply

    def get_name(self) -> str:
        return self.name


@dataclass
class MockUnit:
    """Mock unit data for testing."""
    name: str
    game_start_count: int = 0
    mineral_income_rate: float = 0.0
    energy_recharge_rate: float = 0.0
    max_energy: float = 0.0
    starting_energy: float = 0.0
    is_worker_unit: bool = False

    def get_game_start_count(self) -> int:
        return self.game_start_count

    def get_mineral_income_rate(self) -> float:
        return self.mineral_income_rate

    def get_energy_recharge_rate(self) -> float:
        return self.energy_recharge_rate

    def get_max_energy(self) -> float:
        return self.max_energy

    def get_starting_energy(self) -> float:
        return self.starting_energy

    def is_worker(self) -> bool:
        return self.is_worker_unit

    def get_name(self) -> str:
        return self.name


@dataclass
class MockRaceData:
    """Mock race data for testing."""
    buildings: List[MockBuilding]
    units: List[MockUnit]
    research: List[str] = None

    def __post_init__(self):
        if self.research is None:
            self.research = []


class TestBuildingState(unittest.TestCase):
    """Test BuildingState dataclass."""

    def test_building_state_creation(self):
        """Test creating a BuildingState instance."""
        building_state = BuildingState(
            building_type_id=1,
            building_id=2,
            larvae_count=3,
            max_energy_time=10.0,
            larvae_delay_time=5.0,
            production_boost=1.5,
            status=1
        )

        self.assertEqual(building_state.building_type_id, 1)
        self.assertEqual(building_state.building_id, 2)
        self.assertEqual(building_state.larvae_count, 3)
        self.assertEqual(building_state.max_energy_time, 10.0)
        self.assertEqual(building_state.larvae_delay_time, 5.0)
        self.assertEqual(building_state.production_boost, 1.5)
        self.assertEqual(building_state.status, 1)


class TestUnitState(unittest.TestCase):
    """Test UnitState dataclass."""

    def test_unit_state_creation(self):
        """Test creating a UnitState instance."""
        unit_state = UnitState(
            unit_type_id=1,
            unit_id=2,
            max_energy_time=10.0,
            status=1
        )

        self.assertEqual(unit_state.unit_type_id, 1)
        self.assertEqual(unit_state.unit_id, 2)
        self.assertEqual(unit_state.max_energy_time, 10.0)
        self.assertEqual(unit_state.status, 1)


class TestBuildingStateList(unittest.TestCase):
    """Test BuildingStateList class."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_building = MockBuilding("TestBuilding")
        self.building_list = BuildingStateList(self.mock_building)

    def test_building_state_list_creation(self):
        """Test creating a BuildingStateList instance."""
        self.assertEqual(len(self.building_list), 0)
        self.assertEqual(self.building_list.building_data, self.mock_building)

    def test_add_building_state(self):
        """Test adding a building state to the list."""
        building_state = BuildingState(building_type_id=1, building_id=1)
        self.building_list.append(building_state)

        self.assertEqual(len(self.building_list), 1)
        self.assertEqual(self.building_list[0], building_state)

    def test_clear_building_list(self):
        """Test clearing the building list."""
        building_state = BuildingState(building_type_id=1, building_id=1)
        self.building_list.append(building_state)
        self.assertEqual(len(self.building_list), 1)

        self.building_list.clear()
        self.assertEqual(len(self.building_list), 0)


class TestUnitStateList(unittest.TestCase):
    """Test UnitStateList class."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_unit = MockUnit("TestUnit")
        self.unit_list = UnitStateList(self.mock_unit)

    def test_unit_state_list_creation(self):
        """Test creating a UnitStateList instance."""
        self.assertEqual(len(self.unit_list), 0)
        self.assertEqual(self.unit_list.unit_data, self.mock_unit)

    def test_add_unit_state(self):
        """Test adding a unit state to the list."""
        unit_state = UnitState(unit_type_id=1, unit_id=1)
        self.unit_list.append(unit_state)

        self.assertEqual(len(self.unit_list), 1)
        self.assertEqual(self.unit_list[0], unit_state)

    def test_clear_unit_list(self):
        """Test clearing the unit list."""
        unit_state = UnitState(unit_type_id=1, unit_id=1)
        self.unit_list.append(unit_state)
        self.assertEqual(len(self.unit_list), 1)

        self.unit_list.clear()
        self.assertEqual(len(self.unit_list), 0)


class TestSC2State(unittest.TestCase):
    """Test SC2State class."""

    def setUp(self):
        """Set up test fixtures."""
        # Create mock race data with some buildings and units
        buildings = [
            MockBuilding("CommandCenter", game_start_count=1,
                         is_base_building=True, provided_supply=15),
            MockBuilding("SupplyDepot", game_start_count=0, provided_supply=8),
        ]
        units = [
            MockUnit("SCV", game_start_count=4,
                     is_worker_unit=True, mineral_income_rate=0.9),
            MockUnit("Marine", game_start_count=0),
        ]
        research = ["CombatShield", "Stimpack"]

        self.race_data = MockRaceData(buildings, units, research)
        self.state = SC2State(SC2Race.TERRAN, self.race_data)

    def test_sc2_state_creation(self):
        """Test creating an SC2State instance."""
        self.assertEqual(self.state.race, SC2Race.TERRAN)
        self.assertEqual(self.state.race_data, self.race_data)
        self.assertEqual(self.state.time, 0.0)
        self.assertEqual(self.state.minerals, 0.0)
        self.assertEqual(self.state.gas, 0.0)
        self.assertEqual(self.state.worker_count, 0)
        self.assertEqual(self.state.base_count, 0)

    def test_initialize_arrays(self):
        """Test that arrays are properly initialized."""
        self.assertEqual(len(self.state.building_under_construction), 2)
        self.assertEqual(len(self.state.building_morphing), 2)
        self.assertEqual(len(self.state.buildings), 2)
        self.assertEqual(len(self.state.unit_under_construction), 2)
        self.assertEqual(len(self.state.units), 2)
        self.assertEqual(len(self.state.research_completed), 2)
        self.assertEqual(len(self.state.research_under_construction), 2)

    def test_set_initial_state(self):
        """Test setting initial state."""
        events = []
        self.state.set_initial_state(events)

        # Should have initial buildings and units
        self.assertEqual(self.state.base_count, 1)  # Command Center
        self.assertEqual(self.state.worker_count, 4)  # SCVs
        self.assertEqual(self.state.supply_cap, 15)  # Command Center supply
        self.assertEqual(self.state.workers_on_minerals,
                         4)  # All workers on minerals
        self.assertEqual(self.state.workers_on_gas, 0)  # No workers on gas

    def test_progress_time(self):
        """Test time progression and resource accumulation."""
        events = []
        self.state.set_initial_state(events)

        # Progress time and check resource accumulation
        self.state.progress_time(10.0)  # 10 seconds

        # Workers should have generated minerals from both mineral_income_rate and bonus_mineral_income_rate
        # 4 workers * 0.9 rate * 10 seconds * 2 sources
        expected_minerals = 4 * 0.9 * 10.0 * 2
        self.assertAlmostEqual(self.state.minerals,
                               expected_minerals, places=2)
        self.assertAlmostEqual(self.state.minerals_mined,
                               expected_minerals, places=2)
        self.assertEqual(self.state.time, 10.0)

    def test_get_race_string(self):
        """Test getting race string representation."""
        race_string = self.state.get_race_string()
        self.assertEqual(race_string, "Terran")

    def test_recalculate_income_rates(self):
        """Test income rate recalculation."""
        self.state.workers_on_minerals = 5
        self.state.workers_on_gas = 3

        self.state._recalculate_mineral_income_rate()
        self.state._recalculate_gas_income_rate()

        expected_mineral_rate = 5 * 0.9
        expected_gas_rate = 3 * 0.7

        self.assertAlmostEqual(
            self.state.mineral_income_rate, expected_mineral_rate, places=2)
        self.assertAlmostEqual(self.state.gas_income_rate,
                               expected_gas_rate, places=2)


if __name__ == '__main__':
    unittest.main()
