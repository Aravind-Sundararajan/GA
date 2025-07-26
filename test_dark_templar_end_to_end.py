#!/usr/bin/env python3
"""
End-to-end test for the Dark Templar rush optimization system.

This test loads the example_dark_templar_rush.xml file, parses all components,
configures the GA engine, and runs the complete optimization process to verify
that the entire system works correctly from XML loading to optimization results.
"""

from ga_sc.GA.configuration import GAConfiguration
from ga_sc.GA.engine import GAEngine
from ga_sc.SC2.engine import SC2Engine
from ga_sc.SC2.version import SC2Version
from ga_sc.SC2.race_types import RaceType
import xml.etree.ElementTree as ET
import os
import sys
import time
from typing import Dict, Any, List

# Add the parent directory to the path to import the modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class DarkTemplarEndToEndTest:
    """End-to-end test for Dark Templar rush optimization."""

    def __init__(self):
        self.xml_file = "example_dark_templar_rush.xml"
        self.test_results = {
            "xml_loading": False,
            "target_parsing": False,
            "waypoints_parsing": False,
            "settings_parsing": False,
            "engine_setup": False,
            "optimization_run": False,
            "results_validation": False
        }

    def run_full_test(self) -> bool:
        """Run the complete end-to-end test."""
        print("🚀 Starting Dark Templar End-to-End Test")
        print("=" * 60)

        try:
            # Step 1: Load and parse XML file
            if not self._test_xml_loading():
                return False

            # Step 2: Parse target configuration
            if not self._test_target_parsing():
                return False

            # Step 3: Parse waypoints
            if not self._test_waypoints_parsing():
                return False

            # Step 4: Parse settings
            if not self._test_settings_parsing():
                return False

            # Step 5: Setup engines
            if not self._test_engine_setup():
                return False

            # Step 6: Run optimization
            if not self._test_optimization_run():
                return False

            # Step 7: Validate results
            if not self._test_results_validation():
                return False

            # All tests passed
            self._print_summary()
            return True

        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            import traceback
            traceback.print_exc()
            return False

    def _test_xml_loading(self) -> bool:
        """Test XML file loading."""
        print("\n📁 Step 1: Testing XML File Loading")
        print("-" * 40)

        if not os.path.exists(self.xml_file):
            print(f"❌ XML file {self.xml_file} not found")
            return False

        try:
            tree = ET.parse(self.xml_file)
            root = tree.getroot()

            # Verify root element
            if root.tag != "SpearOfAdunBuildOrder":
                print(f"❌ Unexpected root tag: {root.tag}")
                return False

            # Extract basic attributes
            version = root.get("sc2_version", "")
            race = root.get("race", "")

            print(f"✅ XML file loaded successfully")
            print(f"   Version: {version}")
            print(f"   Race: {race}")

            self.test_results["xml_loading"] = True
            return True

        except Exception as e:
            print(f"❌ Error loading XML: {e}")
            return False

    def _test_target_parsing(self) -> bool:
        """Test target configuration parsing."""
        print("\n🎯 Step 2: Testing Target Configuration Parsing")
        print("-" * 40)

        try:
            tree = ET.parse(self.xml_file)
            root = tree.getroot()

            target_elem = root.find("Target")
            if target_elem is None:
                print("❌ No Target element found")
                return False

            # Parse target data
            target_data = {}

            # Time and supply
            time_elem = target_elem.find("Time")
            if time_elem is not None:
                target_data["target_time"] = float(time_elem.text)

            supply_elem = target_elem.find("Supply")
            if supply_elem is not None:
                target_data["target_supply"] = int(supply_elem.text)

            # Units
            units = {}
            units_elem = target_elem.find("Units")
            if units_elem is not None:
                for unit_elem in units_elem.findall("Unit"):
                    name_elem = unit_elem.find("Name")
                    count_elem = unit_elem.find("Count")
                    if name_elem is not None and count_elem is not None:
                        units[name_elem.text] = int(count_elem.text)
            target_data["units"] = units

            # Buildings
            buildings = {}
            buildings_elem = target_elem.find("Buildings")
            if buildings_elem is not None:
                for building_elem in buildings_elem.findall("Building"):
                    name_elem = building_elem.find("Name")
                    count_elem = building_elem.find("Count")
                    if name_elem is not None and count_elem is not None:
                        buildings[name_elem.text] = int(count_elem.text)
            target_data["buildings"] = buildings

            # Upgrades
            upgrades = []
            upgrades_elem = target_elem.find("Upgrades")
            if upgrades_elem is not None:
                for upgrade_elem in upgrades_elem.findall("Upgrade"):
                    name_elem = upgrade_elem.find("Name")
                    if name_elem is not None:
                        upgrades.append({"name": name_elem.text})
            target_data["upgrades"] = upgrades

            print("✅ Target configuration parsed successfully")
            print(f"   Target Time: {target_data.get('target_time', 0)}s")
            print(f"   Target Supply: {target_data.get('target_supply', 0)}")
            print(f"   Units: {target_data['units']}")
            print(f"   Buildings: {target_data['buildings']}")
            print(f"   Upgrades: {target_data['upgrades']}")

            self.target_data = target_data
            self.test_results["target_parsing"] = True
            return True

        except Exception as e:
            print(f"❌ Error parsing target: {e}")
            return False

    def _test_waypoints_parsing(self) -> bool:
        """Test waypoints parsing."""
        print("\n📍 Step 3: Testing Waypoints Parsing")
        print("-" * 40)

        try:
            tree = ET.parse(self.xml_file)
            root = tree.getroot()

            waypoints = []
            waypoints_elem = root.find("Waypoints")
            if waypoints_elem is not None:
                for wp_elem in waypoints_elem.findall("Waypoint"):
                    waypoint = {}

                    # Time and supply
                    time_elem = wp_elem.find("Time")
                    if time_elem is not None:
                        waypoint["time"] = float(time_elem.text)

                    supply_elem = wp_elem.find("Supply")
                    if supply_elem is not None:
                        waypoint["supply"] = int(supply_elem.text)

                    # Units
                    wp_units = {}
                    wp_units_elem = wp_elem.find("Units")
                    if wp_units_elem is not None:
                        for unit_elem in wp_units_elem.findall("Unit"):
                            name_elem = unit_elem.find("Name")
                            count_elem = unit_elem.find("Count")
                            if name_elem is not None and count_elem is not None:
                                wp_units[name_elem.text] = int(count_elem.text)
                    waypoint["units"] = wp_units

                    # Buildings
                    wp_buildings = {}
                    wp_buildings_elem = wp_elem.find("Buildings")
                    if wp_buildings_elem is not None:
                        for building_elem in wp_buildings_elem.findall("Building"):
                            name_elem = building_elem.find("Name")
                            count_elem = building_elem.find("Count")
                            if name_elem is not None and count_elem is not None:
                                wp_buildings[name_elem.text] = int(
                                    count_elem.text)
                    waypoint["buildings"] = wp_buildings

                    # Upgrades
                    wp_upgrades = []
                    wp_upgrades_elem = wp_elem.find("Upgrades")
                    if wp_upgrades_elem is not None:
                        for upgrade_elem in wp_upgrades_elem.findall("Upgrade"):
                            name_elem = upgrade_elem.find("Name")
                            if name_elem is not None:
                                wp_upgrades.append({"name": name_elem.text})
                    waypoint["upgrades"] = wp_upgrades

                    waypoints.append(waypoint)

            print("✅ Waypoints parsed successfully")
            print(f"   Number of waypoints: {len(waypoints)}")
            for i, wp in enumerate(waypoints):
                print(
                    f"   Waypoint {i+1}: {wp.get('time', 0)}s, {wp.get('supply', 0)} supply")

            self.waypoints = waypoints
            self.test_results["waypoints_parsing"] = True
            return True

        except Exception as e:
            print(f"❌ Error parsing waypoints: {e}")
            return False

    def _test_settings_parsing(self) -> bool:
        """Test settings parsing."""
        print("\n⚙️  Step 4: Testing Settings Parsing")
        print("-" * 40)

        try:
            tree = ET.parse(self.xml_file)
            root = tree.getroot()

            settings_data = {}
            settings_elem = root.find("Settings")
            if settings_elem is not None:
                # GA Basic settings
                ga_basic_elem = settings_elem.find("GABasic")
                if ga_basic_elem is not None:
                    settings_data["ga_basic"] = {
                        "population_size": int(ga_basic_elem.find("PopulationSize").text),
                        "generations": int(ga_basic_elem.find("Generations").text),
                        "mutation_rate": float(ga_basic_elem.find("MutationRate").text),
                        "crossover_rate": float(ga_basic_elem.find("CrossoverRate").text)
                    }

                # GA Advanced settings
                ga_advanced_elem = settings_elem.find("GAAdvanced")
                if ga_advanced_elem is not None:
                    settings_data["ga_advanced"] = {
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
                    settings_data["constraints"] = {
                        "max_apm_constraint": int(constraints_elem.find("MaxAPMConstraint").text),
                        "enable_resource_constraints": constraints_elem.find("EnableResourceConstraints").text.lower() == "true",
                        "mineral_limit": int(constraints_elem.find("MineralLimit").text),
                        "gas_limit": int(constraints_elem.find("GasLimit").text),
                        "enforce_tech_tree_requirements": constraints_elem.find("EnforceTechTreeRequirements").text.lower() == "true"
                    }

            print("✅ Settings parsed successfully")
            print(f"   GA Basic: {settings_data.get('ga_basic', {})}")
            print(f"   GA Advanced: {settings_data.get('ga_advanced', {})}")
            print(f"   Constraints: {settings_data.get('constraints', {})}")

            self.settings_data = settings_data
            self.test_results["settings_parsing"] = True
            return True

        except Exception as e:
            print(f"❌ Error parsing settings: {e}")
            return False

    def _test_engine_setup(self) -> bool:
        """Test engine setup and configuration."""
        print("\n🔧 Step 5: Testing Engine Setup")
        print("-" * 40)

        try:
            # Create SC2 version
            version = SC2Version("Legacy of the Void", "3.0")

            # Create SC2 engine
            sc2_engine = SC2Engine(version)

            # Set target
            sc2_engine.set_target(self.target_data)

            # Create GA engine
            ga_engine = GAEngine(sc2_engine)

            # Configure GA engine from settings
            ga_engine.configure_from_settings(self.settings_data)

            print("✅ Engines setup successfully")
            print(f"   SC2 Version: {version.name} ({version.version_string})")
            print(f"   Target configured: {self.target_data['units']}")
            print(
                f"   GA Population Size: {ga_engine.configuration.population_size}")
            print(f"   GA Generations: {ga_engine.configuration.generations}")

            self.sc2_engine = sc2_engine
            self.ga_engine = ga_engine
            self.test_results["engine_setup"] = True
            return True

        except Exception as e:
            print(f"❌ Error setting up engines: {e}")
            return False

    def _test_optimization_run(self) -> bool:
        """Test the complete optimization process."""
        print("\n🧬 Step 6: Testing Optimization Run")
        print("-" * 40)

        try:
            print("Starting optimization...")
            start_time = time.time()

            # Run optimization
            results = self.ga_engine.optimize()

            end_time = time.time()
            optimization_time = end_time - start_time

            print("✅ Optimization completed successfully")
            print(f"   Time taken: {optimization_time:.2f} seconds")
            print(f"   Best fitness: {results.get('best_fitness', 0):.2f}")
            print(f"   Generations: {results.get('generations', 0)}")
            print(f"   Race type: {results.get('race_type', 'Unknown')}")

            self.optimization_results = results
            self.test_results["optimization_run"] = True
            return True

        except Exception as e:
            print(f"❌ Error during optimization: {e}")
            return False

    def _test_results_validation(self) -> bool:
        """Validate optimization results."""
        print("\n✅ Step 7: Testing Results Validation")
        print("-" * 40)

        try:
            results = self.optimization_results

            # Basic validation
            if not results:
                print("❌ No optimization results")
                return False

            if "best_fitness" not in results:
                print("❌ No best fitness in results")
                return False

            if "best_chromosome" not in results:
                print("❌ No best chromosome in results")
                return False

            if "generations" not in results:
                print("❌ No generations count in results")
                return False

            # Validate fitness value
            best_fitness = results["best_fitness"]
            if best_fitness < 0:
                print("❌ Negative fitness value")
                return False

            # Validate chromosome
            best_chromosome = results["best_chromosome"]
            if best_chromosome is None:
                print("❌ No best chromosome found")
                return False

            print("✅ Results validation passed")
            print(f"   Best fitness: {best_fitness:.2f}")
            print(
                f"   Chromosome genes: {len(best_chromosome.get('genes', []))}")
            print(f"   Generations completed: {results['generations']}")

            self.test_results["results_validation"] = True
            return True

        except Exception as e:
            print(f"❌ Error validating results: {e}")
            return False

    def _print_summary(self):
        """Print test summary."""
        print("\n" + "=" * 60)
        print("🎉 DARK TEMPLAR END-TO-END TEST SUMMARY")
        print("=" * 60)

        all_passed = all(self.test_results.values())

        for test_name, passed in self.test_results.items():
            status = "✅ PASSED" if passed else "❌ FAILED"
            print(f"   {test_name.replace('_', ' ').title()}: {status}")

        print("\n" + "=" * 60)
        if all_passed:
            print(
                "🎉 ALL TESTS PASSED! The Dark Templar optimization system is working correctly.")
        else:
            print("❌ SOME TESTS FAILED. Please check the output above for details.")
        print("=" * 60)


def main():
    """Main test function."""
    print("Dark Templar End-to-End Test")
    print("This test verifies the complete optimization system with the Dark Templar rush example.")
    print()

    # Create and run test
    test = DarkTemplarEndToEndTest()
    success = test.run_full_test()

    if success:
        print("\n🎉 End-to-end test completed successfully!")
        return 0
    else:
        print("\n❌ End-to-end test failed!")
        return 1


if __name__ == "__main__":
    exit(main())
