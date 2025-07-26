"""
Extended tests for SC2Command implementation.

This module provides comprehensive testing for SC2Command functionality,
including edge cases, race-specific commands, and complex scenarios.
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


class TestSC2CommandExtended(unittest.TestCase):
    """Extended test cases for SC2Command class."""

    def setUp(self):
        """Set up test fixtures."""
        self.setup_terran_state()
        self.setup_protoss_state()
        self.setup_zerg_state()

    def setup_terran_state(self):
        """Set up Terran race state for testing."""
        buildings = [
            MockBuilding("CommandCenter", game_start_count=1,
                         is_base_building=True, provided_supply=15),
            MockBuilding("SupplyDepot", game_start_count=1, provided_supply=8),
            MockBuilding("Barracks", game_start_count=1, provided_supply=0),
            MockBuilding("TechLab", game_start_count=1, provided_supply=0),
            MockBuilding("Factory", game_start_count=1, provided_supply=0),
            MockBuilding("Starport", game_start_count=1, provided_supply=0),
            MockBuilding("FusionCore", game_start_count=1, provided_supply=0),
        ]
        units = [
            MockUnit("SCV", game_start_count=4,
                     is_worker_unit=True, mineral_income_rate=0.9),
            MockUnit("Marine", game_start_count=0),
            MockUnit("Marauder", game_start_count=0),
            MockUnit("SiegeTank", game_start_count=0),
        ]
        research = ["CombatShield", "Stimpack", "ConcussiveShells"]

        self.terran_race_data = MockRaceData(buildings, units, research)
        self.terran_state = SC2State(SC2Race.TERRAN, self.terran_race_data)
        self.terran_state.set_initial_state([])

    def setup_protoss_state(self):
        """Set up Protoss race state for testing."""
        buildings = [
            MockBuilding("Nexus", game_start_count=1,
                         is_base_building=True, provided_supply=15),
            MockBuilding("Pylon", game_start_count=1, provided_supply=8),
            MockBuilding("Gateway", game_start_count=1, provided_supply=0),
            MockBuilding("Cybernetics Core", game_start_count=1,
                         provided_supply=0),
            MockBuilding("TwilightCouncil", game_start_count=1,
                         provided_supply=0),
            MockBuilding("RoboticsFacility",
                         game_start_count=0, provided_supply=0),
        ]
        units = [
            MockUnit("Probe", game_start_count=4,
                     is_worker_unit=True, mineral_income_rate=0.9),
            MockUnit("Zealot", game_start_count=0),
            MockUnit("Stalker", game_start_count=0),
            MockUnit("Immortal", game_start_count=0),
        ]
        research = ["Charge", "Blink", "ThermalLance"]

        self.protoss_race_data = MockRaceData(buildings, units, research)
        self.protoss_state = SC2State(SC2Race.PROTOSS, self.protoss_race_data)
        self.protoss_state.set_initial_state([])

    def setup_zerg_state(self):
        """Set up Zerg race state for testing."""
        buildings = [
            MockBuilding("Hatchery", game_start_count=1,
                         is_base_building=True, provided_supply=15),
            MockBuilding("SpawningPool", game_start_count=1,
                         provided_supply=0),
            MockBuilding("EvolutionChamber",
                         game_start_count=1, provided_supply=0),
            MockBuilding("RoachWarren", game_start_count=1, provided_supply=0),
            MockBuilding("HydraliskDen", game_start_count=0,
                         provided_supply=0),
        ]
        units = [
            MockUnit("Drone", game_start_count=4,
                     is_worker_unit=True, mineral_income_rate=0.9),
            MockUnit("Zergling", game_start_count=0),
            MockUnit("Roach", game_start_count=0),
            MockUnit("Hydralisk", game_start_count=0),
        ]
        research = ["MeleeWeapons1",
                    "GlialReconstitution", "EvolveGroovedSpines"]

        self.zerg_race_data = MockRaceData(buildings, units, research)
        self.zerg_state = SC2State(SC2Race.ZERG, self.zerg_race_data)
        self.zerg_state.set_initial_state([])

    def stop_worker_income(self, state):
        """Stop worker income for isolated testing."""
        state.workers_on_minerals = 0
        state.workers_on_gas = 0
        state.bonus_mineral_income_rate = 0.0  # Reset bonus income
        state._recalculate_mineral_income_rate()
        state._recalculate_gas_income_rate()

    def test_terran_unit_build_commands(self):
        """Test Terran unit building commands."""
        self.stop_worker_income(self.terran_state)
        self.terran_state.minerals = 500
        self.terran_state.gas = 200

        # Test Marine build
        marine_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Marine"}
        )
        result = marine_cmd.execute(self.terran_state)
        self.assertTrue(result)
        self.assertEqual(self.terran_state.minerals, 450)  # 500 - 50
        self.assertEqual(self.terran_state.supply, 1)

        # Test Marauder build (requires gas)
        marauder_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Marauder"}
        )
        result = marauder_cmd.execute(self.terran_state)
        self.assertTrue(result)
        self.assertEqual(self.terran_state.minerals, 350)  # 450 - 100
        self.assertEqual(self.terran_state.gas, 175)  # 200 - 25
        self.assertEqual(self.terran_state.supply, 3)  # 1 + 2

    def test_protoss_unit_build_commands(self):
        """Test Protoss unit building commands."""
        self.stop_worker_income(self.protoss_state)
        self.protoss_state.minerals = 500
        self.protoss_state.gas = 200

        # Test Zealot build
        zealot_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Zealot"}
        )
        result = zealot_cmd.execute(self.protoss_state)
        self.assertTrue(result)
        self.assertEqual(self.protoss_state.minerals, 400)  # 500 - 100
        self.assertEqual(self.protoss_state.supply, 2)

        # Test Stalker build (requires gas)
        stalker_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Stalker"}
        )
        result = stalker_cmd.execute(self.protoss_state)
        self.assertTrue(result)
        self.assertEqual(self.protoss_state.minerals, 275)  # 400 - 125
        self.assertEqual(self.protoss_state.gas, 150)  # 200 - 50
        self.assertEqual(self.protoss_state.supply, 4)  # 2 + 2

    def test_zerg_unit_build_commands(self):
        """Test Zerg unit building commands."""
        self.stop_worker_income(self.zerg_state)
        self.zerg_state.minerals = 500
        self.zerg_state.gas = 200

        # Test Zergling build
        zergling_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Zergling"}
        )
        result = zergling_cmd.execute(self.zerg_state)
        self.assertTrue(result)
        self.assertEqual(self.zerg_state.minerals, 450)  # 500 - 50
        self.assertEqual(self.zerg_state.supply, 1)

        # Test Roach build (requires gas)
        roach_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Roach"}
        )
        result = roach_cmd.execute(self.zerg_state)
        self.assertTrue(result)
        self.assertEqual(self.zerg_state.minerals, 375)  # 450 - 75
        self.assertEqual(self.zerg_state.gas, 175)  # 200 - 25
        self.assertEqual(self.zerg_state.supply, 3)  # 1 + 2

    def test_building_commands_all_races(self):
        """Test building commands for all races."""
        # Test Terran buildings
        self.stop_worker_income(self.terran_state)
        self.terran_state.minerals = 300

        supply_depot_cmd = SC2Command(
            command_type=CommandType.BUILD_BUILDING,
            data={"building_name": "SupplyDepot"}
        )
        result = supply_depot_cmd.execute(self.terran_state)
        self.assertTrue(result)
        self.assertEqual(self.terran_state.minerals, 200)  # 300 - 100
        # 15 + 8 + 8 (new SupplyDepot)
        self.assertEqual(self.terran_state.supply_cap, 31)

        # Test Protoss buildings
        self.stop_worker_income(self.protoss_state)
        self.protoss_state.minerals = 300

        pylon_cmd = SC2Command(
            command_type=CommandType.BUILD_BUILDING,
            data={"building_name": "Pylon"}
        )
        result = pylon_cmd.execute(self.protoss_state)
        self.assertTrue(result)
        self.assertEqual(self.protoss_state.minerals, 200)  # 300 - 100
        self.assertEqual(self.protoss_state.supply_cap,
                         31)  # 15 + 8 + 8 (new Pylon)

    def test_upgrade_commands_all_races(self):
        """Test upgrade commands for all races."""
        # Test Terran upgrades
        self.stop_worker_income(self.terran_state)
        self.terran_state.minerals = 200
        self.terran_state.gas = 200

        stimpack_cmd = SC2Command(
            command_type=CommandType.RESEARCH_UPGRADE,
            data={"upgrade_name": "Stimpack"}
        )
        result = stimpack_cmd.execute(self.terran_state)
        self.assertTrue(result)
        # Resources should be spent (accounting for research time)
        self.assertLess(self.terran_state.minerals, 200)
        self.assertLess(self.terran_state.gas, 200)

        # Test Protoss upgrades
        self.stop_worker_income(self.protoss_state)
        self.protoss_state.minerals = 200
        self.protoss_state.gas = 200

        charge_cmd = SC2Command(
            command_type=CommandType.RESEARCH_UPGRADE,
            data={"upgrade_name": "Charge"}
        )
        result = charge_cmd.execute(self.protoss_state)
        self.assertTrue(result)

        # Test Zerg upgrades
        self.stop_worker_income(self.zerg_state)
        self.zerg_state.minerals = 200
        self.zerg_state.gas = 200

        melee_weapons_cmd = SC2Command(
            command_type=CommandType.RESEARCH_UPGRADE,
            data={"upgrade_name": "MeleeWeapons1"}
        )
        result = melee_weapons_cmd.execute(self.zerg_state)
        self.assertTrue(result)

    def test_building_ability_commands(self):
        """Test building ability commands for all races."""
        # Test Terran Mule
        mule_cmd = SC2Command(
            command_type=CommandType.BUILDING_ABILITY,
            data={
                "ability_name": "mule",
                "building_name": "OrbitalCommand"
            }
        )
        result = mule_cmd.execute(self.terran_state)
        self.assertTrue(result)

        # Test Protoss Chrono Boost
        chrono_cmd = SC2Command(
            command_type=CommandType.BUILDING_ABILITY,
            data={
                "ability_name": "chrono_boost",
                "building_name": "Nexus"
            }
        )
        result = chrono_cmd.execute(self.protoss_state)
        self.assertTrue(result)

        # Test Zerg Inject Larva
        inject_cmd = SC2Command(
            command_type=CommandType.BUILDING_ABILITY,
            data={
                "ability_name": "inject_larva",
                "building_name": "Hatchery"
            }
        )
        result = inject_cmd.execute(self.zerg_state)
        self.assertTrue(result)

    def test_unit_ability_commands(self):
        """Test unit ability commands for all races."""
        # Test Terran Stim
        stim_cmd = SC2Command(
            command_type=CommandType.UNIT_ABILITY,
            data={
                "ability_name": "stim",
                "unit_name": "Marine"
            }
        )
        result = stim_cmd.execute(self.terran_state)
        self.assertTrue(result)

        # Test Protoss Blink
        blink_cmd = SC2Command(
            command_type=CommandType.UNIT_ABILITY,
            data={
                "ability_name": "blink",
                "unit_name": "Stalker"
            }
        )
        result = blink_cmd.execute(self.protoss_state)
        self.assertTrue(result)

        # Test Protoss Force Field
        force_field_cmd = SC2Command(
            command_type=CommandType.UNIT_ABILITY,
            data={
                "ability_name": "force_field",
                "unit_name": "Sentry"
            }
        )
        result = force_field_cmd.execute(self.protoss_state)
        self.assertTrue(result)

    def test_expensive_unit_commands(self):
        """Test building expensive units."""
        self.stop_worker_income(self.terran_state)
        self.terran_state.minerals = 1000
        self.terran_state.gas = 500

        # Test Battlecruiser (expensive unit)
        battlecruiser_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Battlecruiser"}
        )
        result = battlecruiser_cmd.execute(self.terran_state)
        self.assertTrue(result)
        self.assertEqual(self.terran_state.minerals, 600)  # 1000 - 400
        self.assertEqual(self.terran_state.gas, 200)  # 500 - 300
        self.assertEqual(self.terran_state.supply, 6)

    def test_expensive_building_commands(self):
        """Test building expensive buildings."""
        self.stop_worker_income(self.terran_state)
        self.terran_state.minerals = 1000
        self.terran_state.gas = 500

        # Test Factory (requires gas)
        factory_cmd = SC2Command(
            command_type=CommandType.BUILD_BUILDING,
            data={"building_name": "Factory"}
        )
        result = factory_cmd.execute(self.terran_state)
        self.assertTrue(result)
        self.assertEqual(self.terran_state.minerals, 850)  # 1000 - 150
        self.assertEqual(self.terran_state.gas, 400)  # 500 - 100

    def test_supply_limited_scenarios(self):
        """Test scenarios where supply is limited."""
        self.stop_worker_income(self.terran_state)
        self.terran_state.minerals = 1000
        self.terran_state.supply_cap = 15  # Only Command Center supply
        self.terran_state.supply = 14  # Almost at cap

        # Should be able to build one marine
        marine_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Marine"}
        )
        result = marine_cmd.execute(self.terran_state)
        self.assertTrue(result)
        self.assertEqual(self.terran_state.supply, 15)

        # Should not be able to build another marine
        marine_cmd2 = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Marine"}
        )
        result2 = marine_cmd2.execute(self.terran_state)
        self.assertFalse(result2)
        self.assertEqual(self.terran_state.supply, 15)  # Unchanged

    def test_resource_insufficient_scenarios(self):
        """Test scenarios with insufficient resources."""
        self.stop_worker_income(self.terran_state)
        self.terran_state.minerals = 25  # Not enough for marine (50)
        self.terran_state.gas = 10  # Not enough for marauder (25)

        # Try to build marine with insufficient minerals
        marine_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Marine"}
        )
        result = marine_cmd.execute(self.terran_state)
        self.assertFalse(result)
        self.assertEqual(self.terran_state.minerals, 25)  # Unchanged

        # Try to build marauder with insufficient gas
        self.terran_state.minerals = 100  # Enough minerals
        marauder_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Marauder"}
        )
        result = marauder_cmd.execute(self.terran_state)
        self.assertFalse(result)
        self.assertEqual(self.terran_state.gas, 10)  # Unchanged

    def test_invalid_command_data(self):
        """Test commands with invalid or missing data."""
        # Missing unit name
        invalid_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={}
        )
        result = invalid_cmd.execute(self.terran_state)
        self.assertFalse(result)

        # Missing building name
        invalid_building_cmd = SC2Command(
            command_type=CommandType.BUILD_BUILDING,
            data={}
        )
        result = invalid_building_cmd.execute(self.terran_state)
        self.assertFalse(result)

        # Missing upgrade name
        invalid_upgrade_cmd = SC2Command(
            command_type=CommandType.RESEARCH_UPGRADE,
            data={}
        )
        result = invalid_upgrade_cmd.execute(self.terran_state)
        self.assertFalse(result)

        # Missing ability name
        invalid_ability_cmd = SC2Command(
            command_type=CommandType.BUILDING_ABILITY,
            data={"building_name": "Barracks"}
        )
        result = invalid_ability_cmd.execute(self.terran_state)
        self.assertFalse(result)

    def test_unknown_unit_building_upgrade(self):
        """Test commands with unknown units, buildings, and upgrades."""
        self.stop_worker_income(self.terran_state)
        self.terran_state.minerals = 1000
        self.terran_state.gas = 500

        # Unknown unit
        unknown_unit_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "UnknownUnit"}
        )
        result = unknown_unit_cmd.execute(self.terran_state)
        self.assertFalse(result)

        # Unknown building
        unknown_building_cmd = SC2Command(
            command_type=CommandType.BUILD_BUILDING,
            data={"building_name": "UnknownBuilding"}
        )
        result = unknown_building_cmd.execute(self.terran_state)
        self.assertFalse(result)

        # Unknown upgrade
        unknown_upgrade_cmd = SC2Command(
            command_type=CommandType.RESEARCH_UPGRADE,
            data={"upgrade_name": "UnknownUpgrade"}
        )
        result = unknown_upgrade_cmd.execute(self.terran_state)
        self.assertFalse(result)

    def test_command_sequence_execution(self):
        """Test executing a sequence of commands."""
        self.stop_worker_income(self.terran_state)
        self.terran_state.minerals = 1000
        self.terran_state.gas = 500

        # Build Supply Depot
        supply_cmd = SC2Command(
            command_type=CommandType.BUILD_BUILDING,
            data={"building_name": "SupplyDepot"}
        )
        result = supply_cmd.execute(self.terran_state)
        self.assertTrue(result)
        # 15 + 8 + 8 (new SupplyDepot)
        self.assertEqual(self.terran_state.supply_cap, 31)

        # Build Barracks
        barracks_cmd = SC2Command(
            command_type=CommandType.BUILD_BUILDING,
            data={"building_name": "Barracks"}
        )
        result = barracks_cmd.execute(self.terran_state)
        self.assertTrue(result)

        # Build Marine
        marine_cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Marine"}
        )
        result = marine_cmd.execute(self.terran_state)
        self.assertTrue(result)
        self.assertEqual(self.terran_state.supply, 1)

    def test_time_advancement_verification(self):
        """Test that commands properly advance game time."""
        initial_time = self.terran_state.time

        # Execute a command
        cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Marine"}
        )
        self.terran_state.minerals = 100
        result = cmd.execute(self.terran_state)

        # Time should have advanced
        self.assertGreater(self.terran_state.time, initial_time)

    def test_command_serialization_edge_cases(self):
        """Test command serialization with edge cases."""
        # Command with complex data
        complex_cmd = SC2Command(
            command_type=CommandType.BUILDING_ABILITY,
            time=123.456,
            data={
                "ability_name": "chrono_boost",
                "building_name": "Nexus",
                "target_building": "Gateway",
                "duration": 20.0
            }
        )

        # Serialize and deserialize
        cmd_dict = complex_cmd.to_dict()
        restored_cmd = SC2Command.from_dict(cmd_dict)

        # Should be equivalent
        self.assertEqual(restored_cmd.command_type, complex_cmd.command_type)
        self.assertEqual(restored_cmd.time, complex_cmd.time)
        self.assertEqual(restored_cmd.data, complex_cmd.data)

    def test_cost_verification_all_races(self):
        """Test cost verification for all races."""
        # Terran units
        cmd_terran = SC2Command(CommandType.BUILD_UNIT, race="Terran")
        marine_costs = cmd_terran._get_unit_costs("Marine")
        self.assertIsNotNone(marine_costs)
        self.assertEqual(marine_costs["minerals"], 50)
        self.assertEqual(marine_costs["supply"], 1)

        # Protoss units
        cmd_protoss = SC2Command(CommandType.BUILD_UNIT, race="Protoss")
        zealot_costs = cmd_protoss._get_unit_costs("Zealot")
        self.assertIsNotNone(zealot_costs)
        self.assertEqual(zealot_costs["minerals"], 100)
        self.assertEqual(zealot_costs["supply"], 2)

        # Zerg units
        cmd_zerg = SC2Command(CommandType.BUILD_UNIT, race="Zerg")
        zergling_costs = cmd_zerg._get_unit_costs("Zergling")
        self.assertIsNotNone(zergling_costs)
        self.assertEqual(zergling_costs["minerals"], 50)
        self.assertEqual(zergling_costs["supply"], 1)

    def test_building_cost_verification(self):
        """Test building cost verification."""
        # Terran buildings
        cmd_terran = SC2Command(CommandType.BUILD_BUILDING, race="Terran")
        supply_depot_costs = cmd_terran._get_building_costs("SupplyDepot")
        self.assertIsNotNone(supply_depot_costs)
        self.assertEqual(supply_depot_costs["minerals"], 100)

        # Protoss buildings
        cmd_protoss = SC2Command(CommandType.BUILD_BUILDING, race="Protoss")
        pylon_costs = cmd_protoss._get_building_costs("Pylon")
        self.assertIsNotNone(pylon_costs)
        self.assertEqual(pylon_costs["minerals"], 100)

        # Zerg buildings
        cmd_zerg = SC2Command(CommandType.BUILD_BUILDING, race="Zerg")
        spawning_pool_costs = cmd_zerg._get_building_costs("Spawning Pool")
        self.assertIsNotNone(spawning_pool_costs)
        self.assertEqual(spawning_pool_costs["minerals"], 200)

    def test_upgrade_cost_verification(self):
        """Test upgrade cost verification."""
        # Terran upgrades
        cmd_terran = SC2Command(CommandType.RESEARCH_UPGRADE, race="Terran")
        stimpack_costs = cmd_terran._get_upgrade_costs("Stimpack")
        self.assertIsNotNone(stimpack_costs)
        self.assertEqual(stimpack_costs["minerals"], 100)
        self.assertEqual(stimpack_costs["gas"], 100)

        # Protoss upgrades
        cmd_protoss = SC2Command(CommandType.RESEARCH_UPGRADE, race="Protoss")
        charge_costs = cmd_protoss._get_upgrade_costs("Charge")
        self.assertIsNotNone(charge_costs)
        self.assertEqual(charge_costs["minerals"], 100)
        self.assertEqual(charge_costs["gas"], 100)

        # Zerg upgrades
        cmd_zerg = SC2Command(CommandType.RESEARCH_UPGRADE, race="Zerg")
        melee_weapons_costs = cmd_zerg._get_upgrade_costs(
            "Melee Attacks Level 1")
        self.assertIsNotNone(melee_weapons_costs)
        self.assertEqual(melee_weapons_costs["minerals"], 100)
        self.assertEqual(melee_weapons_costs["gas"], 100)

    def test_error_handling_robustness(self):
        """Test error handling robustness."""
        # Test with None state
        cmd = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            data={"unit_name": "Marine"}
        )

        # This should handle the error gracefully and return False
        result = cmd.execute(None)
        self.assertFalse(result)

        # Test with invalid command type (should not happen with enum, but test robustness)
        # This is more of a theoretical test since CommandType is an enum


if __name__ == '__main__':
    unittest.main()
