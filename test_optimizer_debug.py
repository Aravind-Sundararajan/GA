#!/usr/bin/env python3
"""
Test script to debug the optimizer's behavior with the Dark Templar rush example.
"""

import xml.etree.ElementTree as ET
from ga_sc.SC2.race_types import RaceType
from ga_sc.GA.configuration import GAConfiguration
from ga_sc.GA.engine import GAEngine
from ga_sc.SC2.engine import SC2Engine
from ga_sc.SC2.version import SC2Version
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def load_dark_templar_example():
    """Load the Dark Templar rush example configuration."""
    xml_file = "example_dark_templar_rush.xml"

    if not os.path.exists(xml_file):
        print(f"❌ XML file {xml_file} not found")
        return None

    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()

        # Extract target data
        target_elem = root.find("Target")
        if target_elem is None:
            print("❌ No Target element found in XML")
            return None

        target_data = {}

        # Extract units
        units = {}
        units_elem = target_elem.find("Units")
        if units_elem is not None:
            for unit_elem in units_elem.findall("Unit"):
                name_elem = unit_elem.find("Name")
                count_elem = unit_elem.find("Count")
                if name_elem is not None and count_elem is not None:
                    units[name_elem.text] = int(count_elem.text)
        target_data["units"] = units

        # Extract buildings
        buildings = {}
        buildings_elem = target_elem.find("Buildings")
        if buildings_elem is not None:
            for building_elem in buildings_elem.findall("Building"):
                name_elem = building_elem.find("Name")
                count_elem = building_elem.find("Count")
                if name_elem is not None and count_elem is not None:
                    buildings[name_elem.text] = int(count_elem.text)
        target_data["buildings"] = buildings

        # Extract upgrades
        upgrades = []
        upgrades_elem = target_elem.find("Upgrades")
        if upgrades_elem is not None:
            for upgrade_elem in upgrades_elem.findall("Upgrade"):
                name_elem = upgrade_elem.find("Name")
                if name_elem is not None:
                    upgrades.append({"name": name_elem.text})
        target_data["upgrades"] = upgrades

        # Extract waypoints
        waypoints = []
        waypoints_elem = root.find("Waypoints")
        if waypoints_elem is not None:
            for wp_elem in waypoints_elem.findall("Waypoint"):
                waypoint = {}

                # Time
                time_elem = wp_elem.find("Time")
                if time_elem is not None:
                    waypoint["time"] = float(time_elem.text)

                # Supply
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

        target_data["waypoints"] = waypoints

        print("✅ Successfully loaded Dark Templar example:")
        print(f"   Target Units: {target_data['units']}")
        print(f"   Target Buildings: {target_data['buildings']}")
        print(f"   Target Upgrades: {target_data['upgrades']}")
        print(f"   Waypoints: {len(target_data['waypoints'])} waypoints")

        return target_data

    except Exception as e:
        print(f"❌ Error loading XML: {e}")
        return None


def test_sc2_engine_validation():
    """Test SC2Engine's ability to validate tech tree requirements."""
    print("\n🔍 Testing SC2Engine tech tree validation...")

    # Create SC2Engine
    version = SC2Version("Legacy of the Void", "3.0")
    sc2_engine = SC2Engine(version)

    # Test some commands that should fail without prerequisites
    test_commands = [
        {"type": "build_building", "building": "Forge",
            "time": 100},  # Should succeed - no requirements
        {"type": "build_building", "building": "DarkShrine",
            "time": 200},  # Should fail - no TwilightCouncil
        {"type": "build_unit", "unit": "DarkTemplar",
            "time": 300},  # Should fail - no DarkShrine
    ]

    for i, test_cmd in enumerate(test_commands):
        print(f"\n   Test {i+1}: {test_cmd}")

        # Clear previous commands
        sc2_engine.clear_commands()

        # Add the test command
        if test_cmd["type"] == "build_building":
            from ga_sc.SC2.command import SC2Command, CommandType
            command = SC2Command(
                command_type=CommandType.BUILD_BUILDING,
                time=test_cmd["time"],
                data={"building_name": test_cmd["building"]}
            )
        elif test_cmd["type"] == "build_unit":
            from ga_sc.SC2.command import SC2Command, CommandType
            command = SC2Command(
                command_type=CommandType.BUILD_UNIT,
                time=test_cmd["time"],
                data={"unit_name": test_cmd["unit"]}
            )
        else:
            continue

        sc2_engine.add_command(command)

        # Execute and check results
        results = sc2_engine.execute_commands()
        print(f"      Success: {results['success']}")
        print(f"      Errors: {results['errors']}")
        print(f"      Final Buildings: {results['buildings']}")


def test_ga_engine_with_dark_templar():
    """Test GAEngine with the Dark Templar example."""
    print("\n🧬 Testing GAEngine with Dark Templar example...")

    # Load the example
    target_data = load_dark_templar_example()
    if not target_data:
        return

    # Create SC2Engine
    version = SC2Version("Legacy of the Void", "3.0")
    sc2_engine = SC2Engine(version)

    # Create GAEngine
    ga_engine = GAEngine(sc2_engine)
    ga_engine.set_race(RaceType.PROTOSS)

    # Set target
    ga_engine.set_target(target_data)

    # Configure GA with smaller parameters for testing
    config = GAConfiguration()
    config.population_size = 10
    config.generations = 5
    config.mutation_rate = 0.2
    config.crossover_rate = 0.8
    ga_engine.configuration = config

    print(f"   GA Configuration:")
    print(f"      Population Size: {config.population_size}")
    print(f"      Generations: {config.generations}")
    print(f"      Mutation Rate: {config.mutation_rate}")
    print(f"      Crossover Rate: {config.crossover_rate}")

    # Run optimization
    print("\n   Running optimization...")
    results = ga_engine.optimize()

    print(f"\n   Results:")
    print(f"      Best Fitness: {results['best_fitness']:.4f}")
    print(f"      Generations Completed: {results['generations']}")
    print(f"      Time Taken: {results['time_taken']:.2f}s")

    # Analyze best chromosome
    if results['best_chromosome']:
        print(f"\n   Best Chromosome Analysis:")
        genes = results['best_chromosome'].get('genes', [])
        print(f"      Total Commands: {len(genes)}")

        # Count command types
        command_counts = {}
        for gene in genes:
            cmd_type = gene.get('type', 'unknown')
            command_counts[cmd_type] = command_counts.get(cmd_type, 0) + 1

        print(f"      Command Types: {command_counts}")

        # Check for key buildings/units
        buildings_built = set()
        units_built = set()
        upgrades_researched = set()

        for gene in genes:
            if gene.get('type') == 'build_building':
                buildings_built.add(gene.get('building', 'unknown'))
            elif gene.get('type') == 'build_unit':
                units_built.add(gene.get('unit', 'unknown'))
            elif gene.get('type') == 'research_upgrade':
                upgrades_researched.add(gene.get('upgrade', 'unknown'))

        print(f"      Buildings Built: {sorted(buildings_built)}")
        print(f"      Units Built: {sorted(units_built)}")
        print(f"      Upgrades Researched: {sorted(upgrades_researched)}")

        # Check if target requirements are met
        target_units = target_data.get('units', {})
        target_buildings = target_data.get('buildings', {})
        target_upgrades = target_data.get('upgrades', [])

        print(f"\n   Target Achievement:")

        # Check units
        for unit, count in target_units.items():
            actual_count = sum(1 for gene in genes if gene.get(
                'type') == 'build_unit' and gene.get('unit') == unit)
            status = "✅" if actual_count >= count else "❌"
            print(f"      {status} {unit}: {actual_count}/{count}")

        # Check buildings
        for building, count in target_buildings.items():
            actual_count = sum(1 for gene in genes if gene.get(
                'type') == 'build_building' and gene.get('building') == building)
            status = "✅" if actual_count >= count else "❌"
            print(f"      {status} {building}: {actual_count}/{count}")

        # Check upgrades
        for upgrade in target_upgrades:
            upgrade_name = upgrade.get('name', '')
            actual_count = sum(1 for gene in genes if gene.get(
                'type') == 'research_upgrade' and gene.get('upgrade') == upgrade_name)
            status = "✅" if actual_count >= 1 else "❌"
            print(f"      {status} {upgrade_name}: {actual_count}/1")
    else:
        print("   ❌ No best chromosome found")


def main():
    """Main test function."""
    print("🚀 Starting Optimizer Debug Test")
    print("=" * 50)

    # Test 1: Load and validate the example
    target_data = load_dark_templar_example()
    if not target_data:
        print("❌ Failed to load example, aborting tests")
        return

    # Test 2: SC2Engine validation
    test_sc2_engine_validation()

    # Test 3: GAEngine with the example
    test_ga_engine_with_dark_templar()

    print("\n" + "=" * 50)
    print("🏁 Debug test completed")


if __name__ == "__main__":
    main()
