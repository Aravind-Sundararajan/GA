"""
Tests for the GA engine API.

This module tests the genetic algorithm engine functionality by directly
using the API classes without mocking.
"""

from ga_sc.sc2.version import SC2Version
from ga_sc.sc2.race_types import RaceType
from ga_sc.sc2.engine import SC2Engine
from ga_sc.GA.engine import GAEngine
import unittest
import sys
import os

# Add the parent directory to the path to import the modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))


class TestGAEngine(unittest.TestCase):
    """Test the GA engine API directly."""

    def setUp(self):
        """Set up test fixtures."""
        # Create SC2 version
        self.version = SC2Version("Legacy of the Void", "4.0.0")

        # Create SC2 engine
        self.sc2_engine = SC2Engine(self.version)

        # Create GA engine
        self.ga_engine = GAEngine(self.sc2_engine)

    def test_ga_engine_initialization(self):
        """Test that GA engine initializes correctly."""
        self.assertIsNotNone(self.ga_engine)
        self.assertIsNotNone(self.ga_engine.sc2_engine)
        self.assertIsNotNone(self.ga_engine.configuration)
        self.assertIsNotNone(self.ga_engine.population)

    def test_set_race(self):
        """Test setting race type."""
        self.ga_engine.set_race(RaceType.PROTOSS)
        self.assertEqual(self.ga_engine.race_type, RaceType.PROTOSS)

        self.ga_engine.set_race(RaceType.TERRAN)
        self.assertEqual(self.ga_engine.race_type, RaceType.TERRAN)

        self.ga_engine.set_race(RaceType.ZERG)
        self.assertEqual(self.ga_engine.race_type, RaceType.ZERG)

    def test_xml_data_loading(self):
        """Test that XML data is loaded correctly."""
        self.ga_engine.set_race(RaceType.PROTOSS)

        # Check that XML data is loaded
        self.assertIsNotNone(self.ga_engine.xml_data)
        self.assertIn('units', self.ga_engine.xml_data)
        self.assertIn('buildings', self.ga_engine.xml_data)
        self.assertIn('research', self.ga_engine.xml_data)
        self.assertIn('costs', self.ga_engine.xml_data)
        self.assertIn('requirements', self.ga_engine.xml_data)

    def test_dynamic_preferred_units(self):
        """Test dynamic preferred units generation."""
        self.ga_engine.set_race(RaceType.PROTOSS)

        # Test with no target set (should use race defaults)
        preferred_units = self.ga_engine._get_dynamic_preferred_units()
        self.assertIsInstance(preferred_units, list)
        self.assertGreater(len(preferred_units), 0)

    def test_dynamic_preferred_buildings(self):
        """Test dynamic preferred buildings generation."""
        self.ga_engine.set_race(RaceType.PROTOSS)

        # Test with no target set (should use race defaults)
        preferred_buildings = self.ga_engine._get_dynamic_preferred_buildings()
        self.assertIsInstance(preferred_buildings, list)
        self.assertGreater(len(preferred_buildings), 0)

    def test_gas_requiring_units(self):
        """Test gas requiring units detection."""
        self.ga_engine.set_race(RaceType.PROTOSS)

        gas_units = self.ga_engine._get_gas_requiring_units()
        self.assertIsInstance(gas_units, list)

        # Should include some gas-requiring units
        if len(gas_units) > 0:
            self.assertIsInstance(gas_units[0], str)

    def test_unit_prerequisites(self):
        """Test unit prerequisites from XML data."""
        self.ga_engine.set_race(RaceType.PROTOSS)

        # Test some common units
        zealot_reqs = self.ga_engine._get_fallback_unit_requirements("Zealot")
        self.assertIsInstance(zealot_reqs, list)
        self.assertIn("Gateway", zealot_reqs)

        stalker_reqs = self.ga_engine._get_fallback_unit_requirements(
            "Stalker")
        self.assertIsInstance(stalker_reqs, list)
        self.assertIn("Gateway", stalker_reqs)
        self.assertIn("Cybernetics Core", stalker_reqs)

    def test_race_specific_config(self):
        """Test race-specific configuration."""
        self.ga_engine.set_race(RaceType.PROTOSS)

        config = self.ga_engine.race_specific_config
        self.assertIn("Protoss", config)

        protoss_config = config["Protoss"]
        self.assertIn("mutation_rate", protoss_config)
        self.assertIn("crossover_rate", protoss_config)
        self.assertIn("preferred_units", protoss_config)
        self.assertIn("preferred_buildings", protoss_config)

    def test_population_initialization(self):
        """Test population initialization."""
        self.ga_engine.set_race(RaceType.PROTOSS)
        self.ga_engine.initialize_population()

        # Check that population is initialized
        self.assertIsNotNone(self.ga_engine.population)
        self.assertEqual(len(self.ga_engine.population.chromosomes),
                         self.ga_engine.configuration.population_size)

    def test_configuration_settings(self):
        """Test configuration settings."""
        # Test setting population size
        self.ga_engine.set_population_size(50)
        self.assertEqual(self.ga_engine.configuration.population_size, 50)

        # Test setting generations
        self.ga_engine.set_generations(100)
        self.assertEqual(self.ga_engine.configuration.generations, 100)

        # Test setting mutation rate
        self.ga_engine.set_mutation_rate(0.1)
        self.assertEqual(self.ga_engine.configuration.mutation_rate, 0.1)

        # Test setting crossover rate
        self.ga_engine.set_crossover_rate(0.8)
        self.assertEqual(self.ga_engine.configuration.crossover_rate, 0.8)

    def test_target_setting(self):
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

        self.ga_engine.set_target(target_data)

        # Check that target is set in SC2 engine
        self.assertIsNotNone(self.ga_engine.sc2_engine.target)
        self.assertEqual(self.ga_engine.sc2_engine.target.units["Zealot"], 10)
        self.assertEqual(self.ga_engine.sc2_engine.target.units["Stalker"], 5)

    def test_race_default_units(self):
        """Test race default units."""
        self.ga_engine.set_race(RaceType.PROTOSS)
        protoss_units = self.ga_engine._get_race_default_units()
        self.assertIsInstance(protoss_units, list)
        self.assertIn("Zealot", protoss_units)
        self.assertIn("Stalker", protoss_units)

        self.ga_engine.set_race(RaceType.TERRAN)
        terran_units = self.ga_engine._get_race_default_units()
        self.assertIsInstance(terran_units, list)
        self.assertIn("Marine", terran_units)

        self.ga_engine.set_race(RaceType.ZERG)
        zerg_units = self.ga_engine._get_race_default_units()
        self.assertIsInstance(zerg_units, list)
        self.assertIn("Zergling", zerg_units)

    def test_race_default_buildings(self):
        """Test race default buildings."""
        self.ga_engine.set_race(RaceType.PROTOSS)
        protoss_buildings = self.ga_engine._get_race_default_buildings()
        self.assertIsInstance(protoss_buildings, list)
        self.assertIn("Gateway", protoss_buildings)
        self.assertIn("Cybernetics Core", protoss_buildings)

        self.ga_engine.set_race(RaceType.TERRAN)
        terran_buildings = self.ga_engine._get_race_default_buildings()
        self.assertIsInstance(terran_buildings, list)
        self.assertIn("Barracks", terran_buildings)

        self.ga_engine.set_race(RaceType.ZERG)
        zerg_buildings = self.ga_engine._get_race_default_buildings()
        self.assertIsInstance(zerg_buildings, list)
        self.assertIn("Spawning Pool", zerg_buildings)


if __name__ == '__main__':
    unittest.main()
