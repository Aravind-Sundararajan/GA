"""
Tests for the SC2 data loader module.

This module tests the XML-based data loading functionality that uses
SCFusion XML files for StarCraft 2 game data.
"""

from ga_sc.data import (
    SC2DataLoader, get_units, get_buildings, get_research,
    get_unit_list, get_building_list, get_research_list,
    get_available_races, get_game_info
)
import unittest
import sys
import os

# Add the parent directory to the path to import the modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))


class TestSC2DataLoader(unittest.TestCase):
    """Test the SC2DataLoader class."""

    def setUp(self):
        """Set up test fixtures."""
        self.loader = SC2DataLoader()

    def test_initialization(self):
        """Test data loader initialization."""
        self.assertIsNotNone(self.loader)
        self.assertIsNotNone(self.loader.data_dir)

    def test_get_available_races(self):
        """Test getting available races."""
        races = self.loader.get_available_races()
        self.assertIsInstance(races, list)
        self.assertIn("Protoss", races)
        self.assertIn("Terran", races)
        self.assertIn("Zerg", races)
        self.assertEqual(len(races), 3)

    def test_get_units_all_races(self):
        """Test getting units for all races."""
        units = self.loader.get_units()
        self.assertIsInstance(units, dict)
        self.assertIn("Protoss", units)
        self.assertIn("Terran", units)
        self.assertIn("Zerg", units)

        # Check that each race has units
        for race, race_units in units.items():
            self.assertIsInstance(race_units, list)
            self.assertGreater(len(race_units), 0)

    def test_get_units_specific_race(self):
        """Test getting units for a specific race."""
        protoss_units = self.loader.get_units("Protoss")
        self.assertIsInstance(protoss_units, dict)
        self.assertIn("Protoss", protoss_units)
        self.assertIsInstance(protoss_units["Protoss"], list)
        self.assertGreater(len(protoss_units["Protoss"]), 0)

        # Check for some expected Protoss units
        protoss_unit_list = protoss_units["Protoss"]
        unit_names = [unit['name'] for unit in protoss_unit_list]
        self.assertIn("Probe", unit_names)
        self.assertIn("Zealot", unit_names)
        self.assertIn("Stalker", unit_names)

    def test_get_buildings_all_races(self):
        """Test getting buildings for all races."""
        buildings = self.loader.get_buildings()
        self.assertIsInstance(buildings, dict)
        self.assertIn("Protoss", buildings)
        self.assertIn("Terran", buildings)
        self.assertIn("Zerg", buildings)

        # Check that each race has buildings
        for race, race_buildings in buildings.items():
            self.assertIsInstance(race_buildings, list)
            self.assertGreater(len(race_buildings), 0)

    def test_get_buildings_specific_race(self):
        """Test getting buildings for a specific race."""
        terran_buildings = self.loader.get_buildings("Terran")
        self.assertIsInstance(terran_buildings, dict)
        self.assertIn("Terran", terran_buildings)
        self.assertIsInstance(terran_buildings["Terran"], list)
        self.assertGreater(len(terran_buildings["Terran"]), 0)

        # Check for some expected Terran buildings
        terran_building_list = terran_buildings["Terran"]
        building_names = [building['name'] for building in terran_building_list]
        self.assertIn("Command Center", building_names)
        self.assertIn("Barracks", building_names)
        self.assertIn("Factory", building_names)

    def test_get_research_all_races(self):
        """Test getting research for all races."""
        research = self.loader.get_research()
        self.assertIsInstance(research, dict)
        self.assertIn("Protoss", research)
        self.assertIn("Terran", research)
        self.assertIn("Zerg", research)

        # Check that each race has research
        for race, race_research in research.items():
            self.assertIsInstance(race_research, list)
            self.assertGreater(len(race_research), 0)

    def test_get_research_specific_race(self):
        """Test getting research for a specific race."""
        zerg_research = self.loader.get_research("Zerg")
        self.assertIsInstance(zerg_research, dict)
        self.assertIn("Zerg", zerg_research)
        self.assertIsInstance(zerg_research["Zerg"], list)
        self.assertGreater(len(zerg_research["Zerg"]), 0)

    def test_get_unit_list(self):
        """Test getting unit list for a specific race."""
        protoss_units = self.loader.get_unit_list("Protoss")
        self.assertIsInstance(protoss_units, list)
        self.assertGreater(len(protoss_units), 0)
        self.assertIn("Probe", protoss_units)
        self.assertIn("Zealot", protoss_units)

    def test_get_building_list(self):
        """Test getting building list for a specific race."""
        terran_buildings = self.loader.get_building_list("Terran")
        self.assertIsInstance(terran_buildings, list)
        self.assertGreater(len(terran_buildings), 0)
        self.assertIn("Command Center", terran_buildings)
        self.assertIn("Barracks", terran_buildings)

    def test_get_research_list(self):
        """Test getting research list for a specific race."""
        zerg_research = self.loader.get_research_list("Zerg")
        self.assertIsInstance(zerg_research, list)
        self.assertGreater(len(zerg_research), 0)

    def test_get_game_info(self):
        """Test getting game information."""
        game_info = self.loader.get_game_info()
        self.assertIsInstance(game_info, dict)
        self.assertIn("short_description", game_info)
        self.assertIn("long_description", game_info)
        self.assertEqual(game_info["short_description"], "StarCraft")
        self.assertEqual(game_info["long_description"],
                         "Starcraft II: Legacy of the Void")

    def test_invalid_race(self):
        """Test behavior with invalid race."""
        invalid_units = self.loader.get_units("InvalidRace")
        self.assertEqual(invalid_units, {"InvalidRace": []})

        invalid_buildings = self.loader.get_buildings("InvalidRace")
        self.assertEqual(invalid_buildings, {"InvalidRace": []})

        invalid_research = self.loader.get_research("InvalidRace")
        self.assertEqual(invalid_research, {"InvalidRace": []})


class TestGlobalFunctions(unittest.TestCase):
    """Test the global convenience functions."""

    def test_get_available_races(self):
        """Test the global get_available_races function."""
        races = get_available_races()
        self.assertIsInstance(races, list)
        self.assertIn("Protoss", races)
        self.assertIn("Terran", races)
        self.assertIn("Zerg", races)

    def test_get_units(self):
        """Test the global get_units function."""
        all_units = get_units()
        self.assertIsInstance(all_units, dict)
        self.assertIn("Protoss", all_units)

        protoss_units = get_units("Protoss")
        self.assertIsInstance(protoss_units, dict)
        self.assertIn("Protoss", protoss_units)

    def test_get_buildings(self):
        """Test the global get_buildings function."""
        all_buildings = get_buildings()
        self.assertIsInstance(all_buildings, dict)
        self.assertIn("Terran", all_buildings)

        terran_buildings = get_buildings("Terran")
        self.assertIsInstance(terran_buildings, dict)
        self.assertIn("Terran", terran_buildings)

    def test_get_research(self):
        """Test the global get_research function."""
        all_research = get_research()
        self.assertIsInstance(all_research, dict)
        self.assertIn("Zerg", all_research)

        zerg_research = get_research("Zerg")
        self.assertIsInstance(zerg_research, dict)
        self.assertIn("Zerg", zerg_research)

    def test_get_unit_list(self):
        """Test the global get_unit_list function."""
        protoss_units = get_unit_list("Protoss")
        self.assertIsInstance(protoss_units, list)
        self.assertGreater(len(protoss_units), 0)

    def test_get_building_list(self):
        """Test the global get_building_list function."""
        terran_buildings = get_building_list("Terran")
        self.assertIsInstance(terran_buildings, list)
        self.assertGreater(len(terran_buildings), 0)

    def test_get_research_list(self):
        """Test the global get_research_list function."""
        zerg_research = get_research_list("Zerg")
        self.assertIsInstance(zerg_research, list)
        self.assertGreater(len(zerg_research), 0)

    def test_get_game_info(self):
        """Test the global get_game_info function."""
        game_info = get_game_info()
        self.assertIsInstance(game_info, dict)
        self.assertIn("short_description", game_info)


if __name__ == '__main__':
    unittest.main()
