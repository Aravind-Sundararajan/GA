"""
Tests for SC2Command implementation.

This module tests the basic functionality of the SC2Command class
and its related components.
"""

import unittest
from unittest.mock import Mock, MagicMock, patch
from dataclasses import dataclass
from typing import List, Dict, Any

from ga_sc.SC2.command import SC2Command, CommandType
from ga_sc.SC2.state import SC2State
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


class TestSC2Command(unittest.TestCase):
    """Test SC2Command class."""

    def setUp(self):
        """Set up test fixtures."""
        # Create mock race data with some buildings and units
        buildings = [
            MockBuilding("CommandCenter", game_start_count=1,
                         is_base_building=True, provided_supply=15),
            MockBuilding("SupplyDepot", game_start_count=0, provided_supply=8),
            MockBuilding("Barracks", game_start_count=0, provided_supply=0),
        ]
        units = [
            MockUnit("SCV", game_start_count=4,
                     is_worker_unit=True, mineral_income_rate=0.9),
            MockUnit("Marine", game_start_count=0),
        ]
        research = ["CombatShield", "Stimpack"]

        self.race_data = MockRaceData(buildings, units, research)
        self.state = SC2State(SC2Race.TERRAN, self.race_data)
        self.state.set_initial_state([])

    def test_command_creation(self):
        """Test creating SC2Command instances."""
        # Test build unit command
        build_unit_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            time=10.0,
            data={"unit_name": "Marine"}
        )
        self.assertEqual(build_unit_cmd.command_type, CommandType.BUILD_UNIT)
        self.assertEqual(build_unit_cmd.time, 10.0)
        self.assertEqual(build_unit_cmd.data["unit_name"], "Marine")

        # Test build building command
        build_building_cmd = SC2Command(
            command_type=CommandType.BUILD_BUILDING,
            time=15.0,
            data={"building_name": "SupplyDepot"}
        )
        self.assertEqual(build_building_cmd.command_type,
                         CommandType.BUILD_BUILDING)
        self.assertEqual(build_building_cmd.time, 15.0)
        self.assertEqual(
            build_building_cmd.data["building_name"], "SupplyDepot")

    def test_build_unit_command_execution(self):
        """Test build unit command execution."""
        # Stop worker income for this test
        self.state.workers_on_minerals = 0
        self.state.workers_on_gas = 0
        self.state.bonus_mineral_income_rate = 0.0  # Reset bonus income
        self.state._recalculate_mineral_income_rate()
        self.state._recalculate_gas_income_rate()

        # Give the state some resources (enough for SupplyDepot + Barracks + Marine)
        self.state.minerals = 300
        self.state.gas = 50

        # Create build unit command (SCV only requires CommandCenter, which is already built)
        cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "SCV"}
        )

        # Execute command
        result = cmd.execute(self.state)

        # Should succeed and add SCV
        self.assertTrue(result)
        self.assertEqual(self.state.supply, 1)  # SCV adds 1 supply
        # SCV costs 50 minerals (300 - 50 = 250)
        self.assertEqual(self.state.minerals, 250)
        self.assertEqual(self.state.gas, 50)  # No gas cost for SCV

    def test_build_unit_command_insufficient_resources(self):
        """Test build unit command with insufficient resources."""
        # Give the state minimal resources
        self.state.minerals = 25  # Not enough for marine (50 minerals)

        # Create build unit command
        cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Marine"}
        )

        # Execute command
        result = cmd.execute(self.state)

        # Should fail due to insufficient resources
        self.assertFalse(result)
        self.assertEqual(self.state.supply, 0)  # No supply added
        self.assertEqual(self.state.minerals, 25)  # Resources unchanged

    def test_build_building_command_execution(self):
        """Test build building command execution."""
        # Stop worker income for this test
        self.state.workers_on_minerals = 0
        self.state.workers_on_gas = 0
        self.state.bonus_mineral_income_rate = 0.0  # Reset bonus income
        self.state._recalculate_mineral_income_rate()
        self.state._recalculate_gas_income_rate()

        # Give the state some resources
        self.state.minerals = 150

        # Create build building command
        cmd = SC2Command(
            command_type=CommandType.BUILD_BUILDING,
            data={"building_name": "SupplyDepot"}
        )

        # Execute command
        result = cmd.execute(self.state)

        # Should succeed and add supply depot
        self.assertTrue(result)
        # Supply depot costs 100 minerals
        self.assertEqual(self.state.minerals, 50)
        # 15 (Command Center) + 8 (Supply Depot)
        self.assertEqual(self.state.supply_cap, 23)

    def test_research_upgrade_command_execution(self):
        """Test research upgrade command execution."""
        # Stop worker income for this test
        self.state.workers_on_minerals = 0
        self.state.workers_on_gas = 0
        self.state.bonus_mineral_income_rate = 0.0  # Reset bonus income
        self.state._recalculate_mineral_income_rate()
        self.state._recalculate_gas_income_rate()

        # Give the state some resources
        self.state.minerals = 100
        self.state.gas = 100

        # Create research upgrade command (use an upgrade that doesn't require prerequisites)
        # Note: Most upgrades require specific buildings, so we'll test with a simple approach
        # For now, we'll test that the command fails gracefully when requirements aren't met
        cmd = SC2Command(
            command_type=CommandType.RESEARCH_UPGRADE,
            data={"upgrade_name": "Stimpack"}
        )

        # Execute command
        result = cmd.execute(self.state)

        # Should fail because we don't have the required buildings (Barracks + TechLab)
        self.assertFalse(result)
        # Resources should not be spent
        self.assertEqual(self.state.minerals, 100)
        self.assertEqual(self.state.gas, 100)

    def test_building_ability_command_execution(self):
        """Test building ability command execution."""
        # Create building ability command
        cmd = SC2Command(
            command_type=CommandType.BUILDING_ABILITY,
            data={
                "ability_name": "chrono_boost",
                "building_name": "Barracks"
            }
        )

        # Execute command
        result = cmd.execute(self.state)

        # Should succeed (simplified implementation)
        self.assertTrue(result)

    def test_unit_ability_command_execution(self):
        """Test unit ability command execution."""
        # Create unit ability command
        cmd = SC2Command(
            command_type=CommandType.UNIT_ABILITY,
            data={
                "ability_name": "stim",
                "unit_name": "Marine"
            }
        )

        # Execute command
        result = cmd.execute(self.state)

        # Should succeed (simplified implementation)
        self.assertTrue(result)

    def test_command_with_invalid_data(self):
        """Test command execution with invalid data."""
        # Create command with missing data
        cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={}  # Missing unit_name
        )

        # Execute command
        result = cmd.execute(self.state)

        # Should fail due to missing data
        self.assertFalse(result)

    def test_command_serialization(self):
        """Test command serialization and deserialization."""
        # Create a command
        original_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            time=10.0,
            data={"unit_name": "Marine", "count": 2}
        )

        # Serialize to dict
        cmd_dict = original_cmd.to_dict()

        # Deserialize from dict
        restored_cmd = SC2Command.from_dict(cmd_dict)

        # Should be equivalent
        self.assertEqual(restored_cmd.command_type, original_cmd.command_type)
        self.assertEqual(restored_cmd.time, original_cmd.time)
        self.assertEqual(restored_cmd.data, original_cmd.data)

    def test_cost_calculation_methods(self):
        """Test cost calculation methods."""
        cmd = SC2Command(CommandType.BUILD_UNIT)

        # Test unit costs
        marine_costs = cmd._get_unit_costs("Marine")
        self.assertIsNotNone(marine_costs)
        self.assertEqual(marine_costs["minerals"], 50)
        self.assertEqual(marine_costs["supply"], 1)
        self.assertEqual(marine_costs["build_time"], 18.0)

        # Test building costs
        supply_depot_costs = cmd._get_building_costs("SupplyDepot")
        self.assertIsNotNone(supply_depot_costs)
        self.assertEqual(supply_depot_costs["minerals"], 100)
        self.assertEqual(supply_depot_costs["build_time"], 18.0)

        # Test upgrade costs
        stimpack_costs = cmd._get_upgrade_costs("Stimpack")
        self.assertIsNotNone(stimpack_costs)
        self.assertEqual(stimpack_costs["minerals"], 100)
        self.assertEqual(stimpack_costs["gas"], 100)
        self.assertEqual(stimpack_costs["research_time"], 100.0)

    def test_unknown_unit_costs(self):
        """Test cost calculation for unknown units."""
        cmd = SC2Command(CommandType.BUILD_UNIT)

        # Test unknown unit
        unknown_costs = cmd._get_unit_costs("UnknownUnit")
        self.assertIsNone(unknown_costs)

    def test_unknown_building_costs(self):
        """Test cost calculation for unknown buildings."""
        cmd = SC2Command(CommandType.BUILD_UNIT)

        # Test unknown building
        unknown_costs = cmd._get_building_costs("UnknownBuilding")
        self.assertIsNone(unknown_costs)

    def test_unknown_upgrade_costs(self):
        """Test cost calculation for unknown upgrades."""
        cmd = SC2Command(CommandType.BUILD_UNIT)

        # Test unknown upgrade
        unknown_costs = cmd._get_upgrade_costs("UnknownUpgrade")
        self.assertIsNone(unknown_costs)

    def test_supply_requirement_check(self):
        """Test supply requirement checking."""
        # Set supply cap to minimum
        self.state.supply_cap = 15
        self.state.supply = 14  # Almost at cap

        # Give resources
        self.state.minerals = 100

        # Try to build SCV (requires 1 supply, only needs CommandCenter which is already built)
        cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "SCV"}
        )

        # Should succeed (14 + 1 <= 15)
        result = cmd.execute(self.state)
        self.assertTrue(result)

        # Try to build another SCV
        cmd2 = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "SCV"}
        )

        # Should fail (15 + 1 > 15)
        result2 = cmd2.execute(self.state)
        self.assertFalse(result2)

    def test_time_advancement(self):
        """Test that commands advance game time."""
        initial_time = self.state.time

        # Give resources
        self.state.minerals = 100

        # Execute build unit command
        cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "SCV"}
        )
        cmd.execute(self.state)

        # Time should have advanced
        self.assertGreater(self.state.time, initial_time)

    def test_error_handling(self):
        """Test error handling in command execution."""
        # Create command with invalid command type
        cmd = SC2Command(
            # Valid type but will cause error in execution
            command_type=CommandType.BUILD_UNIT,
            # This will cause _get_unit_costs to return None
            data={"unit_name": "InvalidUnit"}
        )

        # Execute command - should handle error gracefully
        result = cmd.execute(self.state)

        # Should fail gracefully
        self.assertFalse(result)


class TestCommandType(unittest.TestCase):
    """Test CommandType enumeration."""

    def test_command_type_values(self):
        """Test CommandType enum values."""
        self.assertEqual(CommandType.BUILD_UNIT.value, "build_unit")
        self.assertEqual(CommandType.BUILD_BUILDING.value, "build_building")
        self.assertEqual(CommandType.RESEARCH_UPGRADE.value,
                         "research_upgrade")
        self.assertEqual(CommandType.BUILDING_ABILITY.value,
                         "building_ability")
        self.assertEqual(CommandType.UNIT_ABILITY.value, "unit_ability")

    def test_command_type_comparison(self):
        """Test CommandType comparison."""
        self.assertEqual(CommandType.BUILD_UNIT, CommandType.BUILD_UNIT)
        self.assertNotEqual(CommandType.BUILD_UNIT, CommandType.BUILD_BUILDING)


if __name__ == '__main__':
    unittest.main()
