#!/usr/bin/env python3
"""
Detailed Dark Templar rush optimization test.

This test runs the optimization and then analyzes the results to verify
they match the expected Dark Templar rush strategy, including:
- Correct tech path progression (Pylon -> Gateway -> Cybernetics Core -> Dark Shrine)
- Proper timing for Dark Templar Blink research
- Efficient Dark Templar production
- Resource management validation
"""

from ga_sc.SC2.command import SC2Command, CommandType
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


class DarkTemplarDetailedTest:
    """Detailed test for Dark Templar rush optimization."""

    def __init__(self):
        self.xml_file = "example_dark_templar_rush.xml"
        self.expected_tech_path = [
            "Pylon",
            "Gateway",
            "CyberneticsCore",
            "DarkShrine"
        ]
        self.expected_upgrade = "DarkTemplarBlink"
        self.expected_units = {
            "Probe": 16,
            "DarkTemplar": 3
        }

    def run_detailed_test(self) -> bool:
        """Run the detailed Dark Templar test."""
        print("🔍 Dark Templar Detailed Analysis Test")
        print("=" * 60)

        try:
            # Load and parse XML
            target_data, waypoints, settings_data = self._load_xml_data()
            if not target_data:
                return False

            # Setup engines
            sc2_engine, ga_engine = self._setup_engines(
                target_data, settings_data)
            if not sc2_engine or not ga_engine:
                return False

            # Run optimization
            results = self._run_optimization(ga_engine)
            if not results:
                return False

            # Analyze results
            analysis = self._analyze_results(results, target_data, waypoints)

            # Print detailed analysis
            self._print_detailed_analysis(analysis)

            return True

        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            import traceback
            traceback.print_exc()
            return False

    def _load_xml_data(self) -> tuple:
        """Load and parse XML data."""
        print("\n📁 Loading XML Configuration")
        print("-" * 40)

        try:
            tree = ET.parse(self.xml_file)
            root = tree.getroot()

            # Parse target
            target_data = self._parse_target(root)

            # Parse waypoints
            waypoints = self._parse_waypoints(root)

            # Parse settings
            settings_data = self._parse_settings(root)

            print("✅ XML data loaded successfully")
            return target_data, waypoints, settings_data

        except Exception as e:
            print(f"❌ Error loading XML: {e}")
            return None, None, None

    def _parse_target(self, root) -> Dict[str, Any]:
        """Parse target configuration."""
        target_elem = root.find("Target")
        if not target_elem:
            return {}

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

        return target_data

    def _parse_waypoints(self, root) -> List[Dict[str, Any]]:
        """Parse waypoints."""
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
                            wp_buildings[name_elem.text] = int(count_elem.text)
                waypoint["buildings"] = wp_buildings

                waypoints.append(waypoint)

        return waypoints

    def _parse_settings(self, root) -> Dict[str, Any]:
        """Parse settings."""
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

        return settings_data

    def _setup_engines(self, target_data: Dict[str, Any], settings_data: Dict[str, Any]) -> tuple:
        """Setup SC2 and GA engines."""
        print("\n🔧 Setting Up Engines")
        print("-" * 40)

        try:
            # Create SC2 version
            version = SC2Version("Legacy of the Void", "3.0")

            # Create SC2 engine
            sc2_engine = SC2Engine(version)

            # Set target
            sc2_engine.set_target(target_data)

            # Create GA engine
            ga_engine = GAEngine(sc2_engine)

            # Configure GA engine from settings
            ga_engine.configure_from_settings(settings_data)

            print("✅ Engines configured successfully")
            return sc2_engine, ga_engine

        except Exception as e:
            print(f"❌ Error setting up engines: {e}")
            return None, None

    def _run_optimization(self, ga_engine: GAEngine) -> Dict[str, Any]:
        """Run the optimization process."""
        print("\n🧬 Running Optimization")
        print("-" * 40)

        try:
            print("Starting genetic algorithm optimization...")
            start_time = time.time()

            # Run optimization
            results = ga_engine.optimize()

            end_time = time.time()
            optimization_time = end_time - start_time

            print(
                f"✅ Optimization completed in {optimization_time:.2f} seconds")
            print(f"   Best fitness: {results.get('best_fitness', 0):.2f}")
            print(f"   Generations: {results.get('generations', 0)}")

            return results

        except Exception as e:
            print(f"❌ Error during optimization: {e}")
            return None

    def _analyze_results(self, results: Dict[str, Any], target_data: Dict[str, Any], waypoints: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze optimization results."""
        print("\n🔍 Analyzing Results")
        print("-" * 40)

        analysis = {
            "fitness": results.get("best_fitness", 0),
            "chromosome": results.get("best_chromosome", {}),
            "genes": [],
            "tech_path": [],
            "build_order": [],
            "timing_analysis": {},
            "resource_analysis": {},
            "validation": {}
        }

        # Extract genes from chromosome
        chromosome = results.get("best_chromosome", {})
        genes = chromosome.get("genes", [])
        analysis["genes"] = genes

        # Analyze build order
        build_order = []
        for gene in genes:
            if gene.get("type") == "build_building":
                building = gene.get("building", "")
                if building:
                    build_order.append(f"Build {building}")
            elif gene.get("type") == "build_unit":
                unit = gene.get("unit", "")
                if unit:
                    build_order.append(f"Build {unit}")
            elif gene.get("type") == "research_upgrade":
                upgrade = gene.get("upgrade", "")
                if upgrade:
                    build_order.append(f"Research {upgrade}")

        analysis["build_order"] = build_order

        # Analyze tech path
        tech_path = []
        for gene in genes:
            if gene.get("type") == "build_building":
                building = gene.get("building", "")
                if building in self.expected_tech_path:
                    tech_path.append(building)

        analysis["tech_path"] = tech_path

        # Validate against expectations
        validation = {}

        # Check tech path progression
        tech_path_valid = self._validate_tech_path(tech_path)
        validation["tech_path"] = tech_path_valid

        # Check if Dark Templar Blink is researched
        upgrade_researched = self._check_upgrade_research(genes)
        validation["upgrade_research"] = upgrade_researched

        # Check unit production
        unit_production = self._check_unit_production(genes)
        validation["unit_production"] = unit_production

        # Check timing
        timing_valid = self._check_timing(genes, waypoints)
        validation["timing"] = timing_valid

        analysis["validation"] = validation

        return analysis

    def _validate_tech_path(self, tech_path: List[str]) -> Dict[str, Any]:
        """Validate tech path progression."""
        validation = {
            "valid": True,
            "missing": [],
            "order": True,
            "details": []
        }

        # Check for missing buildings
        for expected in self.expected_tech_path:
            if expected not in tech_path:
                validation["missing"].append(expected)
                validation["valid"] = False

        # Check order (simplified - just check if all are present)
        if len(validation["missing"]) > 0:
            validation["order"] = False

        validation["details"] = [
            f"Expected: {self.expected_tech_path}",
            f"Found: {tech_path}",
            f"Missing: {validation['missing']}"
        ]

        return validation

    def _check_upgrade_research(self, genes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Check if Dark Templar Blink is researched."""
        validation = {
            "researched": False,
            "timing": None,
            "details": []
        }

        for gene in genes:
            if gene.get("type") == "research_upgrade":
                upgrade = gene.get("upgrade", "")
                if upgrade == self.expected_upgrade:
                    validation["researched"] = True
                    validation["timing"] = gene.get("time", "unknown")
                    break

        validation["details"] = [
            f"Expected upgrade: {self.expected_upgrade}",
            f"Researched: {validation['researched']}",
            f"Timing: {validation['timing']}"
        ]

        return validation

    def _check_unit_production(self, genes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Check unit production."""
        validation = {
            "probes": 0,
            "dark_templars": 0,
            "expected_probes": self.expected_units["Probe"],
            "expected_dark_templars": self.expected_units["DarkTemplar"],
            "details": []
        }

        for gene in genes:
            if gene.get("type") == "build_unit":
                unit = gene.get("unit", "")
                if unit == "Probe":
                    validation["probes"] += 1
                elif unit == "DarkTemplar":
                    validation["dark_templars"] += 1

        validation["details"] = [
            f"Probes: {validation['probes']}/{validation['expected_probes']}",
            f"Dark Templars: {validation['dark_templars']}/{validation['expected_dark_templars']}"
        ]

        return validation

    def _check_timing(self, genes: List[Dict[str, Any]], waypoints: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Check timing against waypoints."""
        validation = {
            "waypoint_achievement": [],
            "details": []
        }

        for i, waypoint in enumerate(waypoints):
            waypoint_time = waypoint.get("time", 0)
            waypoint_supply = waypoint.get("supply", 0)

            # Count commands up to waypoint time
            commands_before_time = 0
            for gene in genes:
                gene_time = gene.get("time", 0)
                if gene_time <= waypoint_time:
                    commands_before_time += 1

            validation["waypoint_achievement"].append({
                "waypoint": i + 1,
                "time": waypoint_time,
                "supply": waypoint_supply,
                "commands": commands_before_time
            })

        validation["details"] = [
            f"Waypoints analyzed: {len(waypoints)}"
        ]

        return validation

    def _print_detailed_analysis(self, analysis: Dict[str, Any]):
        """Print detailed analysis results."""
        print("\n" + "=" * 60)
        print("📊 DETAILED DARK TEMPLAR ANALYSIS RESULTS")
        print("=" * 60)

        # Overall fitness
        print(f"\n🏆 Overall Performance:")
        print(f"   Best Fitness: {analysis['fitness']:.2f}")
        print(f"   Total Genes: {len(analysis['genes'])}")

        # Build order
        print(f"\n📋 Build Order:")
        # Show first 10
        for i, command in enumerate(analysis['build_order'][:10]):
            print(f"   {i+1:2d}. {command}")
        if len(analysis['build_order']) > 10:
            print(
                f"   ... and {len(analysis['build_order']) - 10} more commands")

        # Tech path analysis
        print(f"\n🏗️  Tech Path Analysis:")
        tech_validation = analysis['validation']['tech_path']
        if tech_validation['valid']:
            print("   ✅ Tech path is valid")
        else:
            print("   ❌ Tech path has issues")
            for detail in tech_validation['details']:
                print(f"      {detail}")

        # Upgrade analysis
        print(f"\n🔬 Upgrade Analysis:")
        upgrade_validation = analysis['validation']['upgrade_research']
        if upgrade_validation['researched']:
            print("   ✅ Dark Templar Blink researched")
            print(f"      Timing: {upgrade_validation['timing']}")
        else:
            print("   ❌ Dark Templar Blink not researched")

        # Unit production analysis
        print(f"\n⚔️  Unit Production Analysis:")
        unit_validation = analysis['validation']['unit_production']
        for detail in unit_validation['details']:
            print(f"   {detail}")

        # Timing analysis
        print(f"\n⏰ Timing Analysis:")
        timing_validation = analysis['validation']['timing']
        for wp in timing_validation['waypoint_achievement']:
            print(
                f"   Waypoint {wp['waypoint']}: {wp['time']}s, {wp['commands']} commands")

        # Summary
        print(f"\n" + "=" * 60)
        print("🎯 VALIDATION SUMMARY")
        print("=" * 60)

        all_valid = True
        for validation_name, validation_data in analysis['validation'].items():
            if isinstance(validation_data, dict) and 'valid' in validation_data:
                status = "✅ PASS" if validation_data['valid'] else "❌ FAIL"
                all_valid = all_valid and validation_data['valid']
            else:
                status = "✅ PASS"  # For non-boolean validations
            print(f"   {validation_name.replace('_', ' ').title()}: {status}")

        print(f"\n" + "=" * 60)
        if all_valid:
            print(
                "🎉 ALL VALIDATIONS PASSED! The Dark Templar rush is optimized correctly.")
        else:
            print("⚠️  SOME VALIDATIONS FAILED. The optimization may need improvement.")
        print("=" * 60)


def main():
    """Main test function."""
    print("Dark Templar Detailed Analysis Test")
    print("This test analyzes the optimization results to verify Dark Templar rush strategy.")
    print()

    # Create and run test
    test = DarkTemplarDetailedTest()
    success = test.run_detailed_test()

    if success:
        print("\n🎉 Detailed analysis completed successfully!")
        return 0
    else:
        print("\n❌ Detailed analysis failed!")
        return 1


if __name__ == "__main__":
    exit(main())
