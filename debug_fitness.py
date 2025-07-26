#!/usr/bin/env python3
"""
Debug script to understand why GA fitness is 0.00
"""

from ga_sc.SC2.command import SC2Command, CommandType
from ga_sc.GA.engine import GAEngine
from ga_sc.SC2.engine import SC2Engine
from ga_sc.SC2.version import SC2Version
from ga_sc.SC2.race_types import RaceType
import xml.etree.ElementTree as ET
import os
import sys

# Add the parent directory to the path to import the modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def debug_fitness():
    """Debug why fitness is 0.00"""
    print("🔍 Debugging GA Fitness Issues")
    print("=" * 50)

    try:
        # Load XML data
        tree = ET.parse("example_dark_templar_rush.xml")
        root = tree.getroot()

        # Parse target
        target_elem = root.find("Target")
        target_data = {
            "target_time": float(target_elem.find("Time").text),
            "target_supply": int(target_elem.find("Supply").text),
            "units": {},
            "buildings": {},
            "upgrades": [],
            "waypoints": []
        }

        # Parse units
        units_elem = target_elem.find("Units")
        if units_elem:
            for unit_elem in units_elem.findall("Unit"):
                name = unit_elem.find("Name").text
                count = int(unit_elem.find("Count").text)
                target_data["units"][name] = count

        # Parse buildings
        buildings_elem = target_elem.find("Buildings")
        if buildings_elem:
            for building_elem in buildings_elem.findall("Building"):
                name = building_elem.find("Name").text
                count = int(building_elem.find("Count").text)
                target_data["buildings"][name] = count

        # Parse upgrades
        upgrades_elem = target_elem.find("Upgrades")
        if upgrades_elem:
            for upgrade_elem in upgrades_elem.findall("Upgrade"):
                name = upgrade_elem.find("Name").text
                target_data["upgrades"].append(name)

        print(f"Target data: {target_data}")

        # Create engines
        version = SC2Version("Legacy of the Void", "3.0")
        sc2_engine = SC2Engine(version)
        sc2_engine.set_target(target_data)

        ga_engine = GAEngine(sc2_engine)

        # Test a simple chromosome
        print("\n🧬 Testing Simple Chromosome")
        print("-" * 30)

        # Create a simple chromosome with basic commands
        chromosome = ga_engine._create_race_aware_chromosome()
        print(f"Chromosome genes: {len(chromosome.get_genes())}")

        # Test first few genes
        genes = chromosome.get_genes()[:5]
        for i, gene in enumerate(genes):
            print(f"Gene {i}: {gene}")

        # Test fitness evaluation
        print("\n📊 Testing Fitness Evaluation")
        print("-" * 30)

        fitness = ga_engine.evaluate_fitness(chromosome)
        print(f"Fitness: {fitness}")

        # Test command execution directly
        print("\n⚡ Testing Command Execution")
        print("-" * 30)

        sc2_engine.clear_commands()
        commands = ga_engine._chromosome_to_commands(chromosome)

        print(f"Total commands: {len(commands)}")

        # Execute first few commands and see what happens
        for i, command in enumerate(commands[:10]):
            print(f"\nCommand {i}: {command}")
            success = sc2_engine._execute_command(command)
            print(f"Success: {success}")

            if not success:
                print(f"State minerals: {sc2_engine.current_state.minerals}")
                print(f"State gas: {sc2_engine.current_state.gas}")
                print(f"State supply: {sc2_engine.current_state.supply}")
                print(f"State buildings: {sc2_engine.current_state.buildings}")
                print(f"State units: {sc2_engine.current_state.units}")

        # Test full execution
        print("\n🔄 Testing Full Execution")
        print("-" * 30)

        sc2_engine.clear_commands()
        for command in commands:
            sc2_engine.add_command(command)

        results = sc2_engine.execute_commands()
        print(f"Results: {results}")

        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    debug_fitness()
