#!/usr/bin/env python3
"""
Simple script to run Dark Templar Rush optimization and show results.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from ga_sc.sc2.version import SC2Version
from ga_sc.sc2.target import SC2Target
from ga_sc.sc2.waypoint import SC2Waypoint
from ga_sc.sc2.engine import SC2Engine
from ga_sc.GA.engine import GAEngine
from ga_sc.sc2.race_types import RaceType
import xml.etree.ElementTree as ET

def main():
    print("=== Dark Templar Rush Optimization ===")
    
    # Parse XML file
    xml_file_path = "example_dark_templar_rush.xml"
    tree = ET.parse(xml_file_path)
    root = tree.getroot()
    
    # Extract target data
    target_elem = root.find("Target")
    target_data = {
        "time": float(target_elem.find("Time").text),
        "supply": int(target_elem.find("Supply").text),
        "units": {},
        "buildings": {},
        "upgrades": {}
    }
    
    # Parse units
    units_elem = target_elem.find("Units")
    if units_elem is not None:
        for unit in units_elem.findall("Unit"):
            name = unit.find("Name").text
            count = int(unit.find("Count").text)
            target_data["units"][name] = count
    
    # Parse buildings
    buildings_elem = target_elem.find("Buildings")
    if buildings_elem is not None:
        for building in buildings_elem.findall("Building"):
            name = building.find("Name").text
            count = int(building.find("Count").text)
            target_data["buildings"][name] = count
    
    # Parse upgrades
    upgrades_elem = target_elem.find("Upgrades")
    if upgrades_elem is not None:
        for upgrade in upgrades_elem.findall("Upgrade"):
            name = upgrade.find("Name").text
            target_data["upgrades"][name] = True
    
    # Extract waypoints
    waypoints_data = []
    waypoints_elem = root.find("Waypoints")
    if waypoints_elem is not None:
        for waypoint in waypoints_elem.findall("Waypoint"):
            wp_data = {
                "time": float(waypoint.find("Time").text),
                "supply": int(waypoint.find("Supply").text),
                "units": {},
                "buildings": {},
                "upgrades": {}
            }
            
            # Waypoint units
            wp_units_elem = waypoint.find("Units")
            if wp_units_elem is not None:
                for unit in wp_units_elem.findall("Unit"):
                    name = unit.find("Name").text
                    count = int(unit.find("Count").text)
                    wp_data["units"][name] = count
            
            # Waypoint buildings
            wp_buildings_elem = waypoint.find("Buildings")
            if wp_buildings_elem is not None:
                for building in wp_buildings_elem.findall("Building"):
                    name = building.find("Name").text
                    count = int(building.find("Count").text)
                    wp_data["buildings"][name] = count
            
            # Waypoint upgrades
            wp_upgrades_elem = waypoint.find("Upgrades")
            if wp_upgrades_elem is not None:
                for upgrade in wp_upgrades_elem.findall("Upgrade"):
                    name = upgrade.find("Name").text
                    wp_data["upgrades"][name] = True
            
            waypoints_data.append(wp_data)
    
    print(f"Target: {target_data['units']} units by {target_data['time']}s")
    print(f"Required buildings: {target_data['buildings']}")
    print(f"Required upgrades: {list(target_data['upgrades'].keys())}")
    print(f"Waypoints: {len(waypoints_data)}")
    
    # Set up engines
    version = SC2Version("Legacy of the Void", "4.0.0")
    sc2_engine = SC2Engine(version)
    ga_engine = GAEngine(sc2_engine)
    
    # Configure GA
    ga_engine.set_race(RaceType.PROTOSS)
    ga_engine.set_target(target_data)
    
    # Add waypoints
    for wp_data in waypoints_data:
        waypoint = SC2Waypoint(
            time=wp_data["time"],
            supply=wp_data["supply"],
            units=wp_data["units"],
            buildings=wp_data["buildings"],
            upgrades=wp_data["upgrades"]
        )
        ga_engine.sc2_engine.target.add_waypoint(waypoint)
    
    print(f"\nRunning optimization...")
    
    # Configure GA settings for better results
    ga_engine.set_population_size(30)   # Moderate population
    ga_engine.set_generations(10)       # Moderate generations
    ga_engine.set_mutation_rate(0.2)
    ga_engine.set_crossover_rate(0.8)
    
    # Run optimization
    results = ga_engine.optimize()
    
    print(f"\n=== OPTIMIZATION RESULTS ===")
    print(f"Best Fitness: {results['best_fitness']:.4f}")
    print(f"Generations: {results['generations']}")
    print(f"Time: {results['time_taken']:.2f}s")
    
    # Print build order
    best_chromosome = results["best_chromosome"]
    if best_chromosome and "genes" in best_chromosome:
        print(f"\nBUILD ORDER:")
        print("-" * 50)
        genes = best_chromosome["genes"]
        if genes:
            for i, gene in enumerate(genes, 1):
                gene_type = gene.get("type", "Unknown")
                time = gene.get("time", 0)
                
                if gene_type == "build_building":
                    building_name = gene.get("building_name", "Unknown Building")
                    print(f"{i:2d}. [{time:6.1f}s] Build {building_name}")
                elif gene_type == "build_unit":
                    unit_name = gene.get("unit_name", "Unknown Unit")
                    print(f"{i:2d}. [{time:6.1f}s] Build {unit_name}")
                elif gene_type == "research_upgrade":
                    upgrade_name = gene.get("upgrade_name", "Unknown Upgrade")
                    print(f"{i:2d}. [{time:6.1f}s] Research {upgrade_name}")
                else:
                    print(f"{i:2d}. [{time:6.1f}s] {gene_type}")
        else:
            print("No build order commands generated.")
    else:
        print(f"\nBUILD ORDER: No valid chromosome generated.")

if __name__ == "__main__":
    main() 