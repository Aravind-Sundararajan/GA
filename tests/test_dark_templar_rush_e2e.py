#!/usr/bin/env python3
"""
End-to-end test for Dark Templar Rush build order optimization.

This test loads the example_dark_templar_rush.xml file, parses the configuration,
sets up the GA engine, runs optimization, and validates the results.
"""

import unittest
import xml.etree.ElementTree as ET
import os
import sys
from typing import Dict, List, Any

# Add the parent directory to the path to import the modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from ga_sc.sc2.version import SC2Version
from ga_sc.sc2.target import SC2Target
from ga_sc.sc2.waypoint import SC2Waypoint
from ga_sc.sc2.engine import SC2Engine
from ga_sc.GA.engine import GAEngine
from ga_sc.sc2.race_types import RaceType


class TestDarkTemplarRushE2E(unittest.TestCase):
    """End-to-end test for Dark Templar Rush build order optimization."""

    def setUp(self):
        """Set up test fixtures."""
        self.xml_file_path = "example_dark_templar_rush.xml"
        self.assert_file_exists()
        
        # Create SC2 version
        self.version = SC2Version("Legacy of the Void", "4.0.0")
        
        # Create engines
        self.sc2_engine = SC2Engine(self.version)
        self.ga_engine = GAEngine(self.sc2_engine)

    def assert_file_exists(self):
        """Assert that the XML file exists."""
        self.assertTrue(
            os.path.exists(self.xml_file_path),
            f"XML file not found: {self.xml_file_path}"
        )

    def parse_xml_file(self) -> Dict[str, Any]:
        """Parse the XML file and return structured data."""
        tree = ET.parse(self.xml_file_path)
        root = tree.getroot()
        
        data = {
            "version": root.get("sc2_version", ""),
            "race": root.get("race", ""),
            "target": {},
            "waypoints": [],
            "settings": {}
        }
        
        # Parse target configuration
        target_elem = root.find("Target")
        if target_elem is not None:
            # Time and supply
            time_elem = target_elem.find("Time")
            if time_elem is not None:
                data["target"]["target_time"] = float(time_elem.text)
            
            supply_elem = target_elem.find("Supply")
            if supply_elem is not None:
                data["target"]["target_supply"] = int(supply_elem.text)
            
            # Units
            units = {}
            units_elem = target_elem.find("Units")
            if units_elem is not None:
                for unit_elem in units_elem.findall("Unit"):
                    name = unit_elem.find("Name").text
                    count = int(unit_elem.find("Count").text)
                    units[name] = count
            data["target"]["units"] = units
            
            # Buildings
            buildings = {}
            buildings_elem = target_elem.find("Buildings")
            if buildings_elem is not None:
                for building_elem in buildings_elem.findall("Building"):
                    name = building_elem.find("Name").text
                    count = int(building_elem.find("Count").text)
                    buildings[name] = count
            data["target"]["buildings"] = buildings
            
            # Upgrades
            upgrades = []
            upgrades_elem = target_elem.find("Upgrades")
            if upgrades_elem is not None:
                for upgrade_elem in upgrades_elem.findall("Upgrade"):
                    name = upgrade_elem.find("Name").text
                    upgrades.append(name)
            data["target"]["upgrades"] = upgrades
        
        # Parse waypoints
        waypoints_elem = root.find("Waypoints")
        if waypoints_elem is not None:
            for wp_elem in waypoints_elem.findall("Waypoint"):
                waypoint = {
                    "time": float(wp_elem.find("Time").text),
                    "supply": int(wp_elem.find("Supply").text),
                    "units": {},
                    "buildings": {},
                    "upgrades": []
                }
                
                # Waypoint units
                wp_units_elem = wp_elem.find("Units")
                if wp_units_elem is not None:
                    for unit_elem in wp_units_elem.findall("Unit"):
                        name = unit_elem.find("Name").text
                        count = int(unit_elem.find("Count").text)
                        waypoint["units"][name] = count
                
                # Waypoint buildings
                wp_buildings_elem = wp_elem.find("Buildings")
                if wp_buildings_elem is not None:
                    for building_elem in wp_buildings_elem.findall("Building"):
                        name = building_elem.find("Name").text
                        count = int(building_elem.find("Count").text)
                        waypoint["buildings"][name] = count
                
                # Waypoint upgrades
                wp_upgrades_elem = wp_elem.find("Upgrades")
                if wp_upgrades_elem is not None:
                    for upgrade_elem in wp_upgrades_elem.findall("Upgrade"):
                        name = upgrade_elem.find("Name").text
                        waypoint["upgrades"].append(name)
                
                data["waypoints"].append(waypoint)
        
        # Parse settings
        settings_elem = root.find("Settings")
        if settings_elem is not None:
            # GA Basic settings
            ga_basic_elem = settings_elem.find("GABasic")
            if ga_basic_elem is not None:
                data["settings"]["ga_basic"] = {
                    "population_size": int(ga_basic_elem.find("PopulationSize").text),
                    "generations": int(ga_basic_elem.find("Generations").text),
                    "mutation_rate": float(ga_basic_elem.find("MutationRate").text),
                    "crossover_rate": float(ga_basic_elem.find("CrossoverRate").text)
                }
            
            # GA Advanced settings
            ga_advanced_elem = settings_elem.find("GAAdvanced")
            if ga_advanced_elem is not None:
                data["settings"]["ga_advanced"] = {
                    "elite_size": float(ga_advanced_elem.find("EliteSize").text),
                    "selection_pressure": float(ga_advanced_elem.find("SelectionPressure").text),
                    "selection_method": ga_advanced_elem.find("SelectionMethod").text,
                    "crossover_method": ga_advanced_elem.find("CrossoverMethod").text,
                    "mutation_method": ga_advanced_elem.find("MutationMethod").text,
                    "tournament_size": int(ga_advanced_elem.find("TournamentSize").text)
                }
            
            # Constraints
            constraints_elem = settings_elem.find("Constraints")
            if constraints_elem is not None:
                data["settings"]["constraints"] = {
                    "max_apm": int(constraints_elem.find("MaxAPMConstraint").text),
                    "enable_resource_constraints": constraints_elem.find("EnableResourceConstraints").text.lower() == "true",
                    "mineral_limit": int(constraints_elem.find("MineralLimit").text),
                    "gas_limit": int(constraints_elem.find("GasLimit").text),
                    "enforce_tech_tree_requirements": constraints_elem.find("EnforceTechTreeRequirements").text.lower() == "true"
                }
        
        return data

    def test_xml_parsing(self):
        """Test that the XML file can be parsed correctly."""
        data = self.parse_xml_file()
        
        # Validate basic structure
        self.assertEqual(data["version"], "Legacy of the Void")
        self.assertEqual(data["race"], "Protoss")
        
        # Validate target
        target = data["target"]
        self.assertEqual(target["target_time"], 180.0)
        self.assertEqual(target["target_supply"], 50)
        self.assertEqual(target["units"]["DarkTemplar"], 3)
        self.assertEqual(target["units"]["Probe"], 16)
        self.assertEqual(target["buildings"]["Gateway"], 1)
        self.assertEqual(target["buildings"]["CyberneticsCore"], 1)
        self.assertEqual(target["buildings"]["DarkShrine"], 1)
        self.assertEqual(target["buildings"]["Pylon"], 3)
        self.assertIn("DarkTemplarBlink", target["upgrades"])
        
        # Validate waypoints
        waypoints = data["waypoints"]
        self.assertEqual(len(waypoints), 3)
        
        # First waypoint
        wp1 = waypoints[0]
        self.assertEqual(wp1["time"], 30.0)
        self.assertEqual(wp1["supply"], 20)
        self.assertEqual(wp1["units"]["Probe"], 12)
        self.assertEqual(wp1["buildings"]["Pylon"], 1)
        self.assertEqual(wp1["buildings"]["Gateway"], 1)
        
        # Second waypoint
        wp2 = waypoints[1]
        self.assertEqual(wp2["time"], 60.0)
        self.assertEqual(wp2["supply"], 30)
        self.assertEqual(wp2["units"]["Probe"], 16)
        self.assertEqual(wp2["buildings"]["Pylon"], 2)
        self.assertEqual(wp2["buildings"]["Gateway"], 1)
        self.assertEqual(wp2["buildings"]["CyberneticsCore"], 1)
        
        # Third waypoint
        wp3 = waypoints[2]
        self.assertEqual(wp3["time"], 120.0)
        self.assertEqual(wp3["supply"], 40)
        self.assertEqual(wp3["units"]["Probe"], 16)
        self.assertEqual(wp3["buildings"]["Pylon"], 3)
        self.assertEqual(wp3["buildings"]["Gateway"], 1)
        self.assertEqual(wp3["buildings"]["CyberneticsCore"], 1)
        self.assertEqual(wp3["buildings"]["DarkShrine"], 1)
        self.assertIn("DarkTemplarBlink", wp3["upgrades"])
        
        # Validate settings
        settings = data["settings"]
        self.assertEqual(settings["ga_basic"]["population_size"], 10)
        self.assertEqual(settings["ga_basic"]["generations"], 2)
        self.assertEqual(settings["ga_basic"]["mutation_rate"], 0.2)
        self.assertEqual(settings["ga_basic"]["crossover_rate"], 0.8)
        self.assertEqual(settings["constraints"]["max_apm"], 300)

    def test_target_creation(self):
        """Test creating SC2Target from parsed XML data."""
        data = self.parse_xml_file()
        
        # Create target
        target = SC2Target.from_dict(data["target"])
        
        # Validate target properties
        self.assertEqual(target.race, "Protoss")
        self.assertEqual(target.target_time, 180.0)
        self.assertEqual(target.target_supply, 50)
        self.assertEqual(target.units["DarkTemplar"], 3)
        self.assertEqual(target.units["Probe"], 16)
        self.assertEqual(target.buildings["Gateway"], 1)
        self.assertEqual(target.buildings["CyberneticsCore"], 1)
        self.assertEqual(target.buildings["DarkShrine"], 1)
        self.assertEqual(target.buildings["Pylon"], 3)
        self.assertIn("DarkTemplarBlink", target.upgrades)

    def test_waypoint_creation(self):
        """Test creating SC2Waypoint objects from parsed XML data."""
        data = self.parse_xml_file()
        
        # Create waypoints
        waypoints = []
        for wp_data in data["waypoints"]:
            waypoint = SC2Waypoint(
                time=wp_data["time"],
                supply=wp_data["supply"],
                units=wp_data["units"],
                buildings=wp_data["buildings"],
                upgrades=wp_data["upgrades"]
            )
            waypoints.append(waypoint)
        
        # Validate waypoints
        self.assertEqual(len(waypoints), 3)
        
        # First waypoint
        wp1 = waypoints[0]
        self.assertEqual(wp1.time, 30.0)
        self.assertEqual(wp1.supply, 20)
        self.assertEqual(wp1.units["Probe"], 12)
        self.assertEqual(wp1.buildings["Pylon"], 1)
        self.assertEqual(wp1.buildings["Gateway"], 1)
        
        # Second waypoint
        wp2 = waypoints[1]
        self.assertEqual(wp2.time, 60.0)
        self.assertEqual(wp2.supply, 30)
        self.assertEqual(wp2.units["Probe"], 16)
        self.assertEqual(wp2.buildings["Pylon"], 2)
        self.assertEqual(wp2.buildings["Gateway"], 1)
        self.assertEqual(wp2.buildings["CyberneticsCore"], 1)
        
        # Third waypoint
        wp3 = waypoints[2]
        self.assertEqual(wp3.time, 120.0)
        self.assertEqual(wp3.supply, 40)
        self.assertEqual(wp3.units["Probe"], 16)
        self.assertEqual(wp3.buildings["Pylon"], 3)
        self.assertEqual(wp3.buildings["Gateway"], 1)
        self.assertEqual(wp3.buildings["CyberneticsCore"], 1)
        self.assertEqual(wp3.buildings["DarkShrine"], 1)
        self.assertIn("DarkTemplarBlink", wp3.upgrades)

    def test_sc2_engine_setup(self):
        """Test setting up SC2Engine with target and waypoints."""
        data = self.parse_xml_file()
        
        # Create target with waypoints
        target = SC2Target.from_dict(data["target"])
        
        # Add waypoints to target
        for wp_data in data["waypoints"]:
            waypoint = SC2Waypoint(
                time=wp_data["time"],
                supply=wp_data["supply"],
                units=wp_data["units"],
                buildings=wp_data["buildings"],
                upgrades=wp_data["upgrades"]
            )
            target.add_waypoint(waypoint)
        
                # Set target in engine
        self.sc2_engine.set_target(data["target"])
        
        # Add waypoints to the engine's target
        for wp_data in data["waypoints"]:
            waypoint = SC2Waypoint(
                time=wp_data["time"],
                supply=wp_data["supply"],
                units=wp_data["units"],
                buildings=wp_data["buildings"],
                upgrades=wp_data["upgrades"]
            )
            self.sc2_engine.target.add_waypoint(waypoint)

        # Validate engine setup
        self.assertIsNotNone(self.sc2_engine.target)
        self.assertEqual(self.sc2_engine.target.target_time, 180.0)
        self.assertEqual(self.sc2_engine.target.target_supply, 50)
        self.assertEqual(len(self.sc2_engine.target.waypoints), 3)

    def test_ga_engine_setup(self):
        """Test setting up GAEngine with XML configuration."""
        data = self.parse_xml_file()
        
        # Set race
        self.ga_engine.set_race(RaceType.PROTOSS)
        
        # Set target
        self.ga_engine.set_target(data["target"])
        
        # Configure GA settings
        ga_settings = data["settings"]["ga_basic"]
        self.ga_engine.configuration.population_size = ga_settings["population_size"]
        self.ga_engine.configuration.generations = ga_settings["generations"]
        self.ga_engine.configuration.mutation_rate = ga_settings["mutation_rate"]
        self.ga_engine.configuration.crossover_rate = ga_settings["crossover_rate"]
        
        # Validate GA engine setup
        self.assertEqual(self.ga_engine.race_type, RaceType.PROTOSS)
        self.assertIsNotNone(self.ga_engine.sc2_engine.target)
        self.assertEqual(self.ga_engine.configuration.population_size, 10)
        self.assertEqual(self.ga_engine.configuration.generations, 2)
        self.assertEqual(self.ga_engine.configuration.mutation_rate, 0.2)
        self.assertEqual(self.ga_engine.configuration.crossover_rate, 0.8)

    def test_fitness_calculation(self):
        """Test fitness calculation for the dark templar rush target."""
        data = self.parse_xml_file()
        
        # Set up SC2 engine with target
        self.sc2_engine.set_target(data["target"])
        
        # Add waypoints to target
        for wp_data in data["waypoints"]:
            waypoint = SC2Waypoint(
                time=wp_data["time"],
                supply=wp_data["supply"],
                units=wp_data["units"],
                buildings=wp_data["buildings"],
                upgrades=wp_data["upgrades"]
            )
            self.sc2_engine.target.add_waypoint(waypoint)
        
        # Calculate fitness with empty state (should be low)
        empty_fitness = self.sc2_engine._calculate_fitness()
        self.assertIsInstance(empty_fitness, float)
        self.assertGreaterEqual(empty_fitness, 0.0)
        
        # Get multi-objective fitness
        fitness_components = self.sc2_engine.get_multi_objective_fitness()
        self.assertIsInstance(fitness_components, dict)
        self.assertIn("waypoint", fitness_components)
        self.assertIn("time", fitness_components)
        self.assertIn("supply", fitness_components)
        self.assertIn("units", fitness_components)

    def test_end_to_end_optimization(self):
        """Test complete end-to-end optimization process."""
        data = self.parse_xml_file()
        
        # Set up GA engine
        self.ga_engine.set_race(RaceType.PROTOSS)
        
        # Set target in GA engine
        self.ga_engine.set_target(data["target"])
        
        # Add waypoints to the target
        for wp_data in data["waypoints"]:
            waypoint = SC2Waypoint(
                time=wp_data["time"],
                supply=wp_data["supply"],
                units=wp_data["units"],
                buildings=wp_data["buildings"],
                upgrades=wp_data["upgrades"]
            )
            self.ga_engine.sc2_engine.target.add_waypoint(waypoint)
        
        # Configure GA settings (use small values for testing)
        ga_settings = data["settings"]["ga_basic"]
        self.ga_engine.configuration.population_size = min(ga_settings["population_size"], 5)  # Small population for testing
        self.ga_engine.configuration.generations = min(ga_settings["generations"], 2)  # Small generations for testing
        self.ga_engine.configuration.mutation_rate = ga_settings["mutation_rate"]
        self.ga_engine.configuration.crossover_rate = ga_settings["crossover_rate"]
        
        # Run optimization
        results = self.ga_engine.optimize()
        
        # Print the results
        print("\n" + "="*60)
        print("DARK TEMPLAR RUSH BUILD ORDER OPTIMIZATION RESULTS")
        print("="*60)
        print(f"Best Fitness: {results['best_fitness']:.4f}")
        print(f"Generations Completed: {results['generations']}")
        print(f"Time Taken: {results['time_taken']:.2f} seconds")
        print(f"Population Size: {self.ga_engine.configuration.population_size}")
        print(f"Mutation Rate: {self.ga_engine.configuration.mutation_rate}")
        print(f"Crossover Rate: {self.ga_engine.configuration.crossover_rate}")
        
        # Print the build order
        best_chromosome = results["best_chromosome"]
        if best_chromosome and "genes" in best_chromosome:
            print("\nBUILD ORDER:")
            print("-" * 60)
            genes = best_chromosome["genes"]
            if genes:
                for i, gene in enumerate(genes, 1):
                    gene_type = gene.get("type", "Unknown")
                    time = gene.get("time", 0)
                    
                    # Format the command details
                    if gene_type == "build_building":
                        building_name = gene.get("building", "Unknown Building")
                        print(f"{i:2d}. [{time:6.1f}s] Build {building_name}")
                    elif gene_type == "build_unit":
                        unit_name = gene.get("unit", "Unknown Unit")
                        print(f"{i:2d}. [{time:6.1f}s] Build {unit_name}")
                    elif gene_type == "research_upgrade":
                        upgrade_name = gene.get("upgrade", "Unknown Upgrade")
                        print(f"{i:2d}. [{time:6.1f}s] Research {upgrade_name}")
                    else:
                        print(f"{i:2d}. [{time:6.1f}s] {gene_type}")
            else:
                print("No build order commands generated.")
        else:
            print("\nBUILD ORDER: No valid chromosome generated.")
        
        print("="*60)
        
        # Validate results
        self.assertIsInstance(results, dict)
        self.assertIn("best_fitness", results)
        self.assertIn("best_chromosome", results)
        self.assertIn("generations", results)
        self.assertIn("time_taken", results)
        
        # Check that optimization completed
        self.assertIsInstance(results["best_fitness"], float)
        self.assertGreaterEqual(results["best_fitness"], 0.0)
        self.assertIsInstance(results["best_chromosome"], (dict, type(None)))
        self.assertIsInstance(results["generations"], int)
        self.assertIsInstance(results["time_taken"], float)
        
        # Check that we have some results
        self.assertGreaterEqual(results["generations"], 0)
        self.assertGreater(results["time_taken"], 0.0)

    def test_build_order_validation(self):
        """Test that the optimized build order is valid for dark templar rush."""
        data = self.parse_xml_file()
        
        # Set up GA engine with minimal settings for testing
        self.ga_engine.set_race(RaceType.PROTOSS)
        
        # Set target in GA engine
        self.ga_engine.set_target(data["target"])
        
        # Add waypoints to the target
        for wp_data in data["waypoints"]:
            waypoint = SC2Waypoint(
                time=wp_data["time"],
                supply=wp_data["supply"],
                units=wp_data["units"],
                buildings=wp_data["buildings"],
                upgrades=wp_data["upgrades"]
            )
            self.ga_engine.sc2_engine.target.add_waypoint(waypoint)
        
        # Use very small settings for quick testing
        self.ga_engine.configuration.population_size = 3
        self.ga_engine.configuration.generations = 1
        self.ga_engine.configuration.mutation_rate = 0.2
        self.ga_engine.configuration.crossover_rate = 0.8
        
        # Run optimization
        results = self.ga_engine.optimize()
        
        # Get the best chromosome
        best_chromosome = results["best_chromosome"]
        
        # Validate that the chromosome contains the required elements
        if best_chromosome:
            self.assertIn("genes", best_chromosome)
            self.assertIsInstance(best_chromosome["genes"], list)
            
            # Check that we have some genes
            self.assertGreater(len(best_chromosome["genes"]), 0)
            
            # Validate that the genes are properly structured
            for gene in best_chromosome["genes"]:
                self.assertIn("type", gene)
                self.assertIn("time", gene)
                self.assertIsInstance(gene["time"], (int, float))
                self.assertGreaterEqual(gene["time"], 0.0)


if __name__ == "__main__":
    unittest.main() 