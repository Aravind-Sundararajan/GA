"""
Tests for the data loader API.

This module tests the data loading functionality by directly
using the API classes without mocking.
"""

from ga_sc.data import SC2DataLoader, get_units, get_buildings, get_research
import unittest
import sys
import os

# Add the parent directory to the path to import the modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))


class TestDataLoader(unittest.TestCase):
    """Test the data loader API directly."""

    def setUp(self):
        """Set up test fixtures."""
        self.data_loader = SC2DataLoader()

    def test_data_loader_initialization(self):
        """Test that data loader initializes correctly."""
        self.assertIsNotNone(self.data_loader)
        self.assertIsNotNone(self.data_loader.data_dir)

    def test_get_units_protoss(self):
        """Test getting Protoss units data."""
        units_data = get_units("Protoss")

        # Should return a dictionary
        self.assertIsInstance(units_data, dict)
        self.assertIn("Protoss", units_data)

        # Should have units
        protoss_units = units_data["Protoss"]
        self.assertIsInstance(protoss_units, list)
        self.assertGreater(len(protoss_units), 0)

        # Check some common units
        unit_names = [unit["name"] for unit in protoss_units]
        self.assertIn("Probe", unit_names)
        self.assertIn("Zealot", unit_names)
        self.assertIn("Stalker", unit_names)

    def test_get_units_terran(self):
        """Test getting Terran units data."""
        units_data = get_units("Terran")

        # Should return a dictionary
        self.assertIsInstance(units_data, dict)
        self.assertIn("Terran", units_data)

        # Should have units
        terran_units = units_data["Terran"]
        self.assertIsInstance(terran_units, list)
        self.assertGreater(len(terran_units), 0)

        # Check some common units
        unit_names = [unit["name"] for unit in terran_units]
        self.assertIn("SCV From Command Center", unit_names)
        self.assertIn("Marine From Naked Barracks", unit_names)
        self.assertIn("Marauder", unit_names)

    def test_get_units_zerg(self):
        """Test getting Zerg units data."""
        units_data = get_units("Zerg")

        # Should return a dictionary
        self.assertIsInstance(units_data, dict)
        self.assertIn("Zerg", units_data)

        # Should have units
        zerg_units = units_data["Zerg"]
        self.assertIsInstance(zerg_units, list)
        self.assertGreater(len(zerg_units), 0)

        # Check some common units
        unit_names = [unit["name"] for unit in zerg_units]
        self.assertIn("Drone", unit_names)
        self.assertIn("Zergling", unit_names)
        self.assertIn("Roach", unit_names)

    def test_get_buildings_protoss(self):
        """Test getting Protoss buildings data."""
        buildings_data = get_buildings("Protoss")

        # Should return a dictionary
        self.assertIsInstance(buildings_data, dict)
        self.assertIn("Protoss", buildings_data)

        # Should have buildings
        protoss_buildings = buildings_data["Protoss"]
        self.assertIsInstance(protoss_buildings, list)
        self.assertGreater(len(protoss_buildings), 0)

        # Check some common buildings
        building_names = [building["name"] for building in protoss_buildings]
        self.assertIn("Nexus", building_names)
        self.assertIn("Gateway", building_names)
        self.assertIn("Cybernetics Core", building_names)

    def test_get_buildings_terran(self):
        """Test getting Terran buildings data."""
        buildings_data = get_buildings("Terran")

        # Should return a dictionary
        self.assertIsInstance(buildings_data, dict)
        self.assertIn("Terran", buildings_data)

        # Should have buildings
        terran_buildings = buildings_data["Terran"]
        self.assertIsInstance(terran_buildings, list)
        self.assertGreater(len(terran_buildings), 0)

        # Check some common buildings
        building_names = [building["name"] for building in terran_buildings]
        self.assertIn("Command Center", building_names)
        self.assertIn("Barracks", building_names)
        self.assertIn("Factory", building_names)

    def test_get_buildings_zerg(self):
        """Test getting Zerg buildings data."""
        buildings_data = get_buildings("Zerg")

        # Should return a dictionary
        self.assertIsInstance(buildings_data, dict)
        self.assertIn("Zerg", buildings_data)

        # Should have buildings
        zerg_buildings = buildings_data["Zerg"]
        self.assertIsInstance(zerg_buildings, list)
        self.assertGreater(len(zerg_buildings), 0)

        # Check some common buildings
        building_names = [building["name"] for building in zerg_buildings]
        self.assertIn("Hatchery", building_names)
        self.assertIn("Spawning Pool", building_names)
        self.assertIn("Roach Warren", building_names)

    def test_get_research_protoss(self):
        """Test getting Protoss research data."""
        research_data = get_research("Protoss")

        # Should return a dictionary
        self.assertIsInstance(research_data, dict)
        self.assertIn("Protoss", research_data)

        # Should have research
        protoss_research = research_data["Protoss"]
        self.assertIsInstance(protoss_research, list)
        self.assertGreater(len(protoss_research), 0)

        # Check some common upgrades
        research_names = [research["name"] for research in protoss_research]
        self.assertIn("Ground Weapons 1", research_names)
        self.assertIn("Ground Armor 1", research_names)
        self.assertIn("Shields 1", research_names)

    def test_get_research_terran(self):
        """Test getting Terran research data."""
        research_data = get_research("Terran")

        # Should return a dictionary
        self.assertIsInstance(research_data, dict)
        self.assertIn("Terran", research_data)

        # Should have research
        terran_research = research_data["Terran"]
        self.assertIsInstance(terran_research, list)
        self.assertGreater(len(terran_research), 0)

        # Check some common upgrades
        research_names = [research["name"] for research in terran_research]
        self.assertIn("Infantry Weapons 1", research_names)
        self.assertIn("Infantry Armor 1", research_names)
        self.assertIn("Stimpack", research_names)

    def test_get_research_zerg(self):
        """Test getting Zerg research data."""
        research_data = get_research("Zerg")

        # Should return a dictionary
        self.assertIsInstance(research_data, dict)
        self.assertIn("Zerg", research_data)

        # Should have research
        zerg_research = research_data["Zerg"]
        self.assertIsInstance(zerg_research, list)
        self.assertGreater(len(zerg_research), 0)

        # Check some common upgrades
        research_names = [research["name"] for research in zerg_research]
        self.assertIn("Melee Attacks Level 1", research_names)
        self.assertIn("Ground Carapace Level 1", research_names)
        self.assertIn("Metabolic Boost", research_names)

    def test_unit_data_structure(self):
        """Test that unit data has the expected structure."""
        units_data = get_units("Protoss")
        protoss_units = units_data["Protoss"]

        # Check first unit has required fields
        if len(protoss_units) > 0:
            unit = protoss_units[0]
            self.assertIn("name", unit)
            self.assertIn("mineral_cost", unit)
            self.assertIn("gas_cost", unit)
            self.assertIn("build_time", unit)
            self.assertIn("supply", unit)

    def test_building_data_structure(self):
        """Test that building data has the expected structure."""
        buildings_data = get_buildings("Protoss")
        protoss_buildings = buildings_data["Protoss"]

        # Check first building has required fields
        if len(protoss_buildings) > 0:
            building = protoss_buildings[0]
            self.assertIn("name", building)
            self.assertIn("mineral_cost", building)
            self.assertIn("gas_cost", building)
            self.assertIn("build_time", building)

    def test_research_data_structure(self):
        """Test that research data has the expected structure."""
        research_data = get_research("Protoss")
        protoss_research = research_data["Protoss"]

        # Check first research has required fields
        if len(protoss_research) > 0:
            research = protoss_research[0]
            self.assertIn("name", research)
            self.assertIn("mineral_cost", research)
            self.assertIn("gas_cost", research)
            self.assertIn("research_time", research)

    def test_data_loader_methods(self):
        """Test data loader instance methods."""
        # Test getting units through data loader instance
        units_data = self.data_loader.get_units("Protoss")
        self.assertIsInstance(units_data, dict)
        self.assertIn("Protoss", units_data)

        # Test getting buildings through data loader instance
        buildings_data = self.data_loader.get_buildings("Protoss")
        self.assertIsInstance(buildings_data, dict)
        self.assertIn("Protoss", buildings_data)

        # Test getting research through data loader instance
        research_data = self.data_loader.get_research("Protoss")
        self.assertIsInstance(research_data, dict)
        self.assertIn("Protoss", research_data)

    def test_invalid_race_handling(self):
        """Test handling of invalid race names."""
        # Test with invalid race name
        units_data = get_units("InvalidRace")
        self.assertIsInstance(units_data, dict)

        # Should return empty data for invalid race
        if "InvalidRace" in units_data:
            self.assertEqual(len(units_data["InvalidRace"]), 0)

    def test_data_consistency(self):
        """Test that data is consistent across different access methods."""
        # Get data through module functions
        units_module = get_units("Protoss")
        buildings_module = get_buildings("Protoss")
        research_module = get_research("Protoss")

        # Get data through data loader instance
        units_loader = self.data_loader.get_units("Protoss")
        buildings_loader = self.data_loader.get_buildings("Protoss")
        research_loader = self.data_loader.get_research("Protoss")

        # Should be the same
        self.assertEqual(units_module, units_loader)
        self.assertEqual(buildings_module, buildings_loader)
        self.assertEqual(research_module, research_loader)


if __name__ == '__main__':
    unittest.main()
