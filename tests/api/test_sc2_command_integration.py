"""
Integration tests for SC2Command implementation.

This module provides integration testing for SC2Command functionality,
including complex scenarios, command sequences, and integration with
the A* search engine.
"""

import unittest
from unittest.mock import Mock, MagicMock, patch
from dataclasses import dataclass
from typing import List, Dict, Any

from ga_sc.SC2.command import SC2Command, CommandType
from ga_sc.SC2.state import SC2State
from ga_sc.SC2.enums import SC2Race
from ga_sc.AStar.engine import ASEngine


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


class TestSC2CommandIntegration(unittest.TestCase):
    """Integration test cases for SC2Command class."""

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
            MockBuilding("Factory", game_start_count=0, provided_supply=0),
            MockBuilding("Starport", game_start_count=0, provided_supply=0),
            MockBuilding("EngineeringBay", game_start_count=0,
                         provided_supply=0),
            MockBuilding("Armory", game_start_count=0, provided_supply=0),
        ]
        units = [
            MockUnit("SCV", game_start_count=4,
                     is_worker_unit=True, mineral_income_rate=0.9),
            MockUnit("Marine", game_start_count=0),
            MockUnit("Marauder", game_start_count=0),
            MockUnit("SiegeTank", game_start_count=0),
            MockUnit("Battlecruiser", game_start_count=0),
        ]
        research = ["CombatShield", "Stimpack",
                    "ConcussiveShells", "InfantryWeapons1"]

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
            MockBuilding("CyberneticsCore", game_start_count=1,
                         provided_supply=0),
            MockBuilding("TwilightCouncil", game_start_count=1,
                         provided_supply=0),
            MockBuilding("RoboticsFacility",
                         game_start_count=0, provided_supply=0),
            MockBuilding("Stargate", game_start_count=0, provided_supply=0),
            MockBuilding("FleetBeacon", game_start_count=0, provided_supply=0),
            MockBuilding("Forge", game_start_count=0, provided_supply=0),
        ]
        units = [
            MockUnit("Probe", game_start_count=4,
                     is_worker_unit=True, mineral_income_rate=0.9),
            MockUnit("Zealot", game_start_count=0),
            MockUnit("Stalker", game_start_count=0),
            MockUnit("Immortal", game_start_count=0),
            MockUnit("Carrier", game_start_count=0),
        ]
        research = ["Charge", "Blink", "ThermalLance", "GroundWeapons1"]

        self.protoss_race_data = MockRaceData(buildings, units, research)
        self.protoss_state = SC2State(SC2Race.PROTOSS, self.protoss_race_data)
        self.protoss_state.set_initial_state([])

    def setup_zerg_state(self):
        """Set up Zerg race state for testing."""
        buildings = [
            MockBuilding("Hatchery", game_start_count=1,
                         is_base_building=True, provided_supply=15),
            MockBuilding("Lair", game_start_count=1,
                         is_base_building=True, provided_supply=15),
            MockBuilding("SpawningPool", game_start_count=1,
                         provided_supply=0),
            MockBuilding("EvolutionChamber",
                         game_start_count=1, provided_supply=0),
            MockBuilding("RoachWarren", game_start_count=1, provided_supply=0),
            MockBuilding("HydraliskDen", game_start_count=0,
                         provided_supply=0),
            MockBuilding("Spire", game_start_count=0, provided_supply=0),
        ]
        units = [
            MockUnit("Drone", game_start_count=4,
                     is_worker_unit=True, mineral_income_rate=0.9),
            MockUnit("Zergling", game_start_count=0),
            MockUnit("Roach", game_start_count=0),
            MockUnit("Hydralisk", game_start_count=0),
            MockUnit("Mutalisk", game_start_count=0),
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

    def test_complete_build_order_sequence(self):
        """Test a complete build order sequence."""
        self.stop_worker_income(self.terran_state)
        self.terran_state.minerals = 1000
        self.terran_state.gas = 500

        # Execute a complete build order sequence
        commands = [
            # Build Supply Depot
            SC2Command(CommandType.BUILD_BUILDING, data={
                       "building_name": "SupplyDepot"}),
            # Build Barracks
            SC2Command(CommandType.BUILD_BUILDING, data={
                       "building_name": "Barracks"}),
            # Build Marine
            SC2Command(CommandType.BUILD_UNIT, data={"unit_name": "Marine"}),
            # Build Marine
            SC2Command(CommandType.BUILD_UNIT, data={"unit_name": "Marine"}),
            # Build Factory
            SC2Command(CommandType.BUILD_BUILDING, data={
                       "building_name": "Factory"}),
            # Build Siege Tank
            SC2Command(CommandType.BUILD_UNIT, data={
                       "unit_name": "SiegeTank"}),
        ]

        # Execute all commands
        for cmd in commands:
            result = cmd.execute(self.terran_state)
            self.assertTrue(result, f"Command {cmd.command_type} failed")

        # Verify final state
        # 2 Marines (1 each) + 1 Siege Tank (3)
        self.assertEqual(self.terran_state.supply, 5)
        # 15 + 8 + 8 (new SupplyDepot)
        self.assertEqual(self.terran_state.supply_cap, 31)

    def test_protoss_tech_tree_progression(self):
        """Test Protoss tech tree progression."""
        self.stop_worker_income(self.protoss_state)
        self.protoss_state.minerals = 1000
        self.protoss_state.gas = 500

        # Execute tech tree progression
        commands = [
            # Build Pylon
            SC2Command(CommandType.BUILD_BUILDING,
                       data={"building_name": "Pylon"}),
            # Build Gateway
            SC2Command(CommandType.BUILD_BUILDING, data={
                       "building_name": "Gateway"}),
            # Build Cybernetics Core
            SC2Command(CommandType.BUILD_BUILDING, data={
                       "building_name": "CyberneticsCore"}),
            # Build Zealot
            SC2Command(CommandType.BUILD_UNIT, data={"unit_name": "Zealot"}),
            # Build Stalker
            SC2Command(CommandType.BUILD_UNIT, data={"unit_name": "Stalker"}),
            # Research Blink
            SC2Command(CommandType.RESEARCH_UPGRADE,
                       data={"upgrade_name": "Blink"}),
        ]

        # Execute all commands
        for cmd in commands:
            result = cmd.execute(self.protoss_state)
            self.assertTrue(result, f"Command {cmd.command_type} failed")

        # Verify final state
        self.assertEqual(self.protoss_state.supply, 4)  # 1 Zealot + 1 Stalker

    def test_zerg_unit_composition(self):
        """Test Zerg unit composition building."""
        self.stop_worker_income(self.zerg_state)
        self.zerg_state.minerals = 1000
        self.zerg_state.gas = 500

        # Execute unit composition
        commands = [
            # Build Spawning Pool
            SC2Command(CommandType.BUILD_BUILDING, data={
                       "building_name": "SpawningPool"}),
            # Build Roach Warren
            SC2Command(CommandType.BUILD_BUILDING, data={
                       "building_name": "RoachWarren"}),
            # Build Zerglings
            SC2Command(CommandType.BUILD_UNIT, data={"unit_name": "Zergling"}),
            SC2Command(CommandType.BUILD_UNIT, data={"unit_name": "Zergling"}),
            SC2Command(CommandType.BUILD_UNIT, data={"unit_name": "Zergling"}),
            # Build Roaches
            SC2Command(CommandType.BUILD_UNIT, data={"unit_name": "Roach"}),
            SC2Command(CommandType.BUILD_UNIT, data={"unit_name": "Roach"}),
        ]

        # Execute all commands
        for cmd in commands:
            result = cmd.execute(self.zerg_state)
            self.assertTrue(result, f"Command {cmd.command_type} failed")

        # Verify final state
        self.assertEqual(self.zerg_state.supply, 7)  # 3 Zerglings + 2 Roaches

    def test_resource_management_scenarios(self):
        """Test resource management in complex scenarios."""
        self.stop_worker_income(self.terran_state)
        self.terran_state.minerals = 200
        self.terran_state.gas = 100

        # Try to build expensive unit with insufficient resources
        battlecruiser_cmd = SC2Command(
            CommandType.BUILD_UNIT,
            data={"unit_name": "Battlecruiser"}
        )
        result = battlecruiser_cmd.execute(self.terran_state)
        self.assertFalse(result)  # Should fail due to insufficient resources

        # Build affordable units instead
        marine_cmd = SC2Command(
            CommandType.BUILD_UNIT,
            data={"unit_name": "Marine"}
        )
        result = marine_cmd.execute(self.terran_state)
        self.assertTrue(result)

        marauder_cmd = SC2Command(
            CommandType.BUILD_UNIT,
            data={"unit_name": "Marauder"}
        )
        result = marauder_cmd.execute(self.terran_state)
        self.assertTrue(result)

    def test_supply_management_scenarios(self):
        """Test supply management in complex scenarios."""
        self.stop_worker_income(self.terran_state)
        self.terran_state.minerals = 1000
        self.terran_state.supply_cap = 15  # Only Command Center supply

        # Build units until supply cap
        for i in range(15):
            marine_cmd = SC2Command(
                CommandType.BUILD_UNIT,
                data={"unit_name": "Marine"}
            )
            result = marine_cmd.execute(self.terran_state)
            if i < 15:
                self.assertTrue(result)
            else:
                self.assertFalse(result)  # Should fail at supply cap

        self.assertEqual(self.terran_state.supply, 15)

        # Build Supply Depot to increase supply cap
        supply_cmd = SC2Command(
            CommandType.BUILD_BUILDING,
            data={"building_name": "SupplyDepot"}
        )
        result = supply_cmd.execute(self.terran_state)
        self.assertTrue(result)
        self.assertEqual(self.terran_state.supply_cap, 23)  # 15 + 8

        # Now can build more units
        marine_cmd = SC2Command(
            CommandType.BUILD_UNIT,
            data={"unit_name": "Marine"}
        )
        result = marine_cmd.execute(self.terran_state)
        self.assertTrue(result)

    def test_upgrade_progression_scenarios(self):
        """Test upgrade progression scenarios."""
        self.stop_worker_income(self.terran_state)
        self.terran_state.minerals = 500
        self.terran_state.gas = 500

        # Execute upgrade progression
        commands = [
            # Build Engineering Bay
            SC2Command(CommandType.BUILD_BUILDING, data={
                       "building_name": "EngineeringBay"}),
            # Research Infantry Weapons 1
            SC2Command(CommandType.RESEARCH_UPGRADE, data={
                       "upgrade_name": "InfantryWeapons1"}),
            # Research Infantry Armor 1
            SC2Command(CommandType.RESEARCH_UPGRADE, data={
                       "upgrade_name": "InfantryArmor1"}),
        ]

        # Execute all commands
        for cmd in commands:
            result = cmd.execute(self.terran_state)
            self.assertTrue(result, f"Command {cmd.command_type} failed")

    def test_ability_usage_scenarios(self):
        """Test ability usage scenarios."""
        # Test building abilities
        building_abilities = [
            SC2Command(CommandType.BUILDING_ABILITY,
                       data={"ability_name": "chrono_boost", "building_name": "Nexus"}),
            SC2Command(CommandType.BUILDING_ABILITY,
                       data={"ability_name": "mule", "building_name": "OrbitalCommand"}),
            SC2Command(CommandType.BUILDING_ABILITY,
                       data={"ability_name": "inject_larva", "building_name": "Hatchery"}),
        ]

        for cmd in building_abilities:
            # Use any state for simplified testing
            result = cmd.execute(self.terran_state)
            self.assertTrue(result)

        # Test unit abilities
        unit_abilities = [
            SC2Command(CommandType.UNIT_ABILITY,
                       data={"ability_name": "stim", "unit_name": "Marine"}),
            SC2Command(CommandType.UNIT_ABILITY,
                       data={"ability_name": "blink", "unit_name": "Stalker"}),
            SC2Command(CommandType.UNIT_ABILITY,
                       data={"ability_name": "force_field", "unit_name": "Sentry"}),
        ]

        for cmd in unit_abilities:
            # Use any state for simplified testing
            result = cmd.execute(self.terran_state)
            self.assertTrue(result)

    def test_command_validation_scenarios(self):
        """Test command validation scenarios."""
        # Test invalid commands
        invalid_commands = [
            SC2Command(CommandType.BUILD_UNIT, data={}),  # Missing unit name
            # Missing building name
            SC2Command(CommandType.BUILD_BUILDING, data={}),
            SC2Command(CommandType.RESEARCH_UPGRADE,
                       data={}),  # Missing upgrade name
            SC2Command(CommandType.BUILDING_ABILITY, data={
                       "building_name": "Barracks"}),  # Missing ability
            SC2Command(CommandType.UNIT_ABILITY, data={
                       "unit_name": "Marine"}),  # Missing ability
        ]

        for cmd in invalid_commands:
            result = cmd.execute(self.terran_state)
            self.assertFalse(
                result, f"Invalid command {cmd.command_type} should have failed")

        # Test unknown entities
        unknown_commands = [
            SC2Command(CommandType.BUILD_UNIT, data={
                       "unit_name": "UnknownUnit"}),
            SC2Command(CommandType.BUILD_BUILDING, data={
                       "building_name": "UnknownBuilding"}),
            SC2Command(CommandType.RESEARCH_UPGRADE, data={
                       "upgrade_name": "UnknownUpgrade"}),
        ]

        for cmd in unknown_commands:
            result = cmd.execute(self.terran_state)
            self.assertFalse(
                result, f"Unknown entity command {cmd.command_type} should have failed")

    def test_time_progression_scenarios(self):
        """Test time progression scenarios."""
        initial_time = self.terran_state.time

        # Execute multiple commands and verify time progression
        commands = [
            SC2Command(CommandType.BUILD_UNIT, data={"unit_name": "Marine"}),
            SC2Command(CommandType.BUILD_BUILDING, data={
                       "building_name": "SupplyDepot"}),
            SC2Command(CommandType.RESEARCH_UPGRADE,
                       data={"upgrade_name": "Stimpack"}),
        ]

        self.terran_state.minerals = 1000
        self.terran_state.gas = 500

        for cmd in commands:
            cmd.execute(self.terran_state)

        # Time should have advanced significantly
        self.assertGreater(self.terran_state.time, initial_time + 10.0)

    def test_state_consistency_scenarios(self):
        """Test state consistency after command execution."""
        self.stop_worker_income(self.terran_state)
        initial_minerals = 1000
        initial_gas = 500
        self.terran_state.minerals = initial_minerals
        self.terran_state.gas = initial_gas

        # Execute a series of commands
        commands = [
            SC2Command(CommandType.BUILD_UNIT, data={
                       "unit_name": "Marine"}),  # 50 minerals
            SC2Command(CommandType.BUILD_UNIT, data={
                       "unit_name": "Marauder"}),  # 100 minerals, 25 gas
            SC2Command(CommandType.BUILD_BUILDING, data={
                       "building_name": "SupplyDepot"}),  # 100 minerals
        ]

        for cmd in commands:
            cmd.execute(self.terran_state)

        # Verify state consistency
        expected_minerals = initial_minerals - 50 - 100 - 100
        expected_gas = initial_gas - 25
        expected_supply = 3  # 1 Marine + 1 Marauder

        self.assertEqual(self.terran_state.minerals, expected_minerals)
        self.assertEqual(self.terran_state.gas, expected_gas)
        self.assertEqual(self.terran_state.supply, expected_supply)

    def test_race_specific_scenarios(self):
        """Test race-specific scenarios."""
        # Test Terran-specific scenarios
        self.stop_worker_income(self.terran_state)
        self.terran_state.minerals = 1000
        self.terran_state.gas = 500

        # Terran: Build Factory and Siege Tank
        factory_cmd = SC2Command(CommandType.BUILD_BUILDING, data={
                                 "building_name": "Factory"})
        result = factory_cmd.execute(self.terran_state)
        self.assertTrue(result)

        siege_tank_cmd = SC2Command(CommandType.BUILD_UNIT, data={
                                    "unit_name": "SiegeTank"})
        result = siege_tank_cmd.execute(self.terran_state)
        self.assertTrue(result)

        # Test Protoss-specific scenarios
        self.stop_worker_income(self.protoss_state)
        self.protoss_state.minerals = 1000
        self.protoss_state.gas = 800

        # Protoss: Build Stargate, FleetBeacon, and Carrier
        stargate_cmd = SC2Command(CommandType.BUILD_BUILDING, data={
                                  "building_name": "Stargate"})
        result = stargate_cmd.execute(self.protoss_state)
        self.assertTrue(result)

        fleet_beacon_cmd = SC2Command(CommandType.BUILD_BUILDING, data={
            "building_name": "FleetBeacon"})
        result = fleet_beacon_cmd.execute(self.protoss_state)
        self.assertTrue(result)

        carrier_cmd = SC2Command(CommandType.BUILD_UNIT, data={
                                 "unit_name": "Carrier"})
        result = carrier_cmd.execute(self.protoss_state)
        self.assertTrue(result)

        # Test Zerg-specific scenarios
        self.stop_worker_income(self.zerg_state)
        self.zerg_state.minerals = 1000
        self.zerg_state.gas = 500

        # Zerg: Build Spire and Mutalisk
        spire_cmd = SC2Command(CommandType.BUILD_BUILDING, data={
                               "building_name": "Spire"})
        result = spire_cmd.execute(self.zerg_state)
        self.assertTrue(result)

        mutalisk_cmd = SC2Command(CommandType.BUILD_UNIT, data={
                                  "unit_name": "Mutalisk"})
        result = mutalisk_cmd.execute(self.zerg_state)
        self.assertTrue(result)


if __name__ == '__main__':
    unittest.main()
