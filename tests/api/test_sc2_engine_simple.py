"""
Simple tests for the SC2 engine API.

This module tests basic SC2 engine functionality without requiring
full initialization that might cause issues.
"""

from ga_sc.sc2.target import SC2Target
from ga_sc.sc2.command import SC2Command, CommandType
from ga_sc.sc2.version import SC2Version
import unittest
import sys
import os

# Add the parent directory to the path to import the modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))


class TestSC2EngineSimple(unittest.TestCase):
    """Test basic SC2 engine components without full initialization."""

    def test_version_creation(self):
        """Test SC2 version creation."""
        version = SC2Version("Legacy of the Void", "4.0.0")

        self.assertEqual(version.name, "Legacy of the Void")
        self.assertEqual(version.version_string, "4.0.0")
        self.assertIsNotNone(version.description)
        self.assertIsNotNone(version.data_path)

    def test_command_creation(self):
        """Test SC2 command creation."""
        command = SC2Command(
            command_type=CommandType.BUILD_UNIT,
            time=60.0,
            data={"unit_name": "Zealot"}
        )

        self.assertEqual(command.command_type, CommandType.BUILD_UNIT)
        self.assertEqual(command.time, 60.0)
        self.assertEqual(command.data["unit_name"], "Zealot")

    def test_target_creation(self):
        """Test SC2 target creation."""
        target_data = {
            "units": {"Zealot": 10, "Stalker": 5},
            "target_time": 300.0,
            "target_supply": 100,
            "buildings": {"Gateway": 2, "Cybernetics Core": 1},
            "upgrades": ["Ground Weapons 1"]
        }

        target = SC2Target.from_dict(target_data)

        self.assertEqual(target.units["Zealot"], 10)
        self.assertEqual(target.units["Stalker"], 5)
        self.assertEqual(target.target_time, 300.0)
        self.assertEqual(target.target_supply, 100)
        self.assertEqual(target.buildings["Gateway"], 2)
        self.assertEqual(target.buildings["Cybernetics Core"], 1)
        self.assertIn("Ground Weapons 1", target.upgrades)

    def test_command_types(self):
        """Test all command types."""
        command_types = [
            CommandType.BUILD_UNIT,
            CommandType.BUILD_BUILDING,
            CommandType.RESEARCH_UPGRADE,
            CommandType.BUILDING_ABILITY,
            CommandType.UNIT_ABILITY
        ]

        for cmd_type in command_types:
            command = SC2Command(
                command_type=cmd_type,
                time=0.0,
                data={}
            )
            self.assertEqual(command.command_type, cmd_type)

    def test_target_serialization(self):
        """Test target serialization."""
        target_data = {
            "units": {"Zealot": 5},
            "target_time": 300.0,
            "target_supply": 50
        }

        target = SC2Target.from_dict(target_data)
        target_dict = target.to_dict()

        # Should contain expected keys
        self.assertIn("units", target_dict)
        self.assertIn("target_time", target_dict)
        self.assertIn("target_supply", target_dict)

        # Values should match
        self.assertEqual(target_dict["units"], target_data["units"])
        self.assertEqual(target_dict["target_time"],
                         target_data["target_time"])
        self.assertEqual(target_dict["target_supply"],
                         target_data["target_supply"])


if __name__ == '__main__':
    unittest.main()
