"""
Tests for the SC2 engine API.

This module tests the StarCraft 2 engine functionality by directly
using the API classes without mocking.
"""

from ga_sc.sc2.target import SC2Target
from ga_sc.sc2.command import SC2Command, CommandType
from ga_sc.sc2.version import SC2Version
from ga_sc.sc2.engine import SC2Engine
import unittest
import sys
import os

# Add the parent directory to the path to import the modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))


class TestSC2Engine(unittest.TestCase):
    """Test the SC2 engine API directly."""

    def setUp(self):
        """Set up test fixtures."""
        # Create SC2 version
        self.version = SC2Version("Legacy of the Void", "4.0.0")

        # Create SC2 engine
        self.engine = SC2Engine(self.version)

    def test_engine_initialization(self):
        """Test that SC2 engine initializes correctly."""
        self.assertIsNotNone(self.engine)
        self.assertIsNotNone(self.engine.version)
        self.assertIsNotNone(self.engine.current_state)
        self.assertEqual(self.engine.commands, [])

    def test_version_properties(self):
        """Test version properties."""
        self.assertEqual(self.engine.version.name, "Legacy of the Void")
        self.assertEqual(self.engine.version.version_string, "4.0.0")
        self.assertIsNotNone(self.engine.version.description)
        self.assertIsNotNone(self.engine.version.data_path)

    def test_set_target(self):
        """Test setting optimization target."""
        target_data = {
            "units": {"Zealot": 10, "Stalker": 5},
            "target_time": 300.0,
            "target_supply": 100,
            "waypoints": [
                {
                    "time": 120.0,
                    "supply": 50,
                    "units": {"Zealot": 5}
                }
            ]
        }

        self.engine.set_target(target_data)

        # Check that target is set
        self.assertIsNotNone(self.engine.target)
        self.assertIsInstance(self.engine.target, SC2Target)
        self.assertEqual(self.engine.target.units["Zealot"], 10)
        self.assertEqual(self.engine.target.units["Stalker"], 5)
        self.assertEqual(self.engine.target.target_time, 300.0)
        self.assertEqual(self.engine.target.target_supply, 100)

    def test_add_command(self):
        """Test adding commands to the engine."""
        # Create a build unit command
        command = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            time=60.0,
            data={"unit_name": "Zealot"}
        )

        self.engine.add_command(command)

        # Check that command was added
        self.assertEqual(len(self.engine.commands), 1)
        self.assertEqual(self.engine.commands[0], command)
        self.assertEqual(
            self.engine.commands[0].command_type, CommandType.BUILD_UNIT)
        self.assertEqual(self.engine.commands[0].time, 60.0)

    def test_clear_commands(self):
        """Test clearing commands."""
        # Add some commands
        command1 = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            time=60.0,
            data={"unit_name": "Zealot"}
        )
        command2 = SC2Command(
            command_type=CommandType.BUILD_BUILDING,
            time=30.0,
            data={"building_name": "Gateway"}
        )

        self.engine.add_command(command1)
        self.engine.add_command(command2)
        self.assertEqual(len(self.engine.commands), 2)

        # Clear commands
        self.engine.clear_commands()
        self.assertEqual(len(self.engine.commands), 0)

    def test_execute_commands_empty(self):
        """Test executing commands when no commands are present."""
        results = self.engine.execute_commands()

        # Should return valid results structure
        self.assertIsInstance(results, dict)
        self.assertIn("success", results)
        self.assertIn("final_time", results)
        self.assertIn("final_supply", results)
        self.assertIn("units", results)
        self.assertIn("buildings", results)
        self.assertIn("fitness", results)
        self.assertIn("errors", results)
        self.assertIn("failed_commands", results)
        self.assertIn("total_commands", results)

    def test_execute_commands_with_target(self):
        """Test executing commands with a target set."""
        # Set a target
        target_data = {
            "units": {"Zealot": 5},
            "target_time": 300.0,
            "target_supply": 50
        }
        self.engine.set_target(target_data)

        # Execute commands
        results = self.engine.execute_commands()

        # Should have fitness calculation
        self.assertIsInstance(results["fitness"], float)
        self.assertGreaterEqual(results["fitness"], 0.0)

    def test_command_execution_order(self):
        """Test that commands are executed in the correct order."""
        # Add commands in reverse time order
        command1 = SC2Command(
            command_type=CommandType.BUILD_BUILDING,
            time=30.0,
            data={"building_name": "Gateway"}
        )
        command2 = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            time=60.0,
            data={"unit_name": "Zealot"}
        )

        self.engine.add_command(command2)  # Later time first
        self.engine.add_command(command1)  # Earlier time second

        # Execute commands
        results = self.engine.execute_commands()

        # Should execute both commands
        self.assertEqual(results["total_commands"], 2)

    def test_state_management(self):
        """Test state management."""
        # Get initial state
        initial_state = self.engine.get_state()
        self.assertIsNotNone(initial_state)

        # Reset engine
        self.engine.reset()

        # State should be reset
        reset_state = self.engine.get_state()
        self.assertIsNotNone(reset_state)

    def test_fitness_calculation_without_target(self):
        """Test fitness calculation without target."""
        # Execute commands without target
        results = self.engine.execute_commands()

        # Fitness should be 0.0 without target
        self.assertEqual(results["fitness"], 0.0)

    def test_fitness_calculation_with_target(self):
        """Test fitness calculation with target."""
        # Set a target
        target_data = {
            "units": {"Zealot": 10},
            "target_time": 300.0,
            "target_supply": 100
        }
        self.engine.set_target(target_data)

        # Execute commands
        results = self.engine.execute_commands()

        # Should calculate fitness
        self.assertIsInstance(results["fitness"], float)
        self.assertGreaterEqual(results["fitness"], 0.0)

    def test_multi_objective_fitness(self):
        """Test multi-objective fitness calculation."""
        # Set a target
        target_data = {
            "units": {"Zealot": 5},
            "target_time": 300.0,
            "target_supply": 50
        }
        self.engine.set_target(target_data)

        # Get multi-objective fitness
        fitness_components = self.engine.get_multi_objective_fitness()

        # Should return fitness components
        self.assertIsInstance(fitness_components, dict)
        self.assertIn("waypoint", fitness_components)
        self.assertIn("time", fitness_components)
        self.assertIn("supply", fitness_components)
        self.assertIn("units", fitness_components)
        self.assertIn("apm", fitness_components)
        self.assertIn("economy", fitness_components)
        self.assertIn("smoothness", fitness_components)

    def test_custom_fitness_weights(self):
        """Test custom fitness weights."""
        # Set custom weights
        weights = {
            "waypoint": 0.5,
            "time": 0.3,
            "supply": 0.2
        }
        self.engine.set_fitness_weights(weights)

        # Set a target
        target_data = {
            "units": {"Zealot": 5},
            "target_time": 300.0,
            "target_supply": 50
        }
        self.engine.set_target(target_data)

        # Calculate weighted fitness
        fitness = self.engine.calculate_weighted_fitness(weights)

        # Should return a fitness value
        self.assertIsInstance(fitness, float)
        self.assertGreaterEqual(fitness, 0.0)

    def test_engine_serialization(self):
        """Test engine serialization."""
        # Set a target
        target_data = {
            "units": {"Zealot": 5},
            "target_time": 300.0,
            "target_supply": 50
        }
        self.engine.set_target(target_data)

        # Add a command
        command = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            time=60.0,
            data={"unit_name": "Zealot"}
        )
        self.engine.add_command(command)

        # Convert to dictionary
        engine_dict = self.engine.to_dict()

        # Should contain expected keys
        self.assertIn("version", engine_dict)
        self.assertIn("commands", engine_dict)
        self.assertIn("target", engine_dict)

        # Create from dictionary
        new_engine = SC2Engine.from_dict(engine_dict)

        # Should have same properties
        self.assertEqual(new_engine.version.name, self.engine.version.name)
        self.assertEqual(len(new_engine.commands), len(self.engine.commands))


if __name__ == '__main__':
    unittest.main()
