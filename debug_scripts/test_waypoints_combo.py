#!/usr/bin/env python3
"""
Test script for waypoints table combo box functionality.
"""

from ga_sc.child_window import VERSION_RACE_UNITS, VERSION_RACE_BUILDINGS, RACE_UNITS, RACE_BUILDINGS
from ga_sc.SC2.version import SC2Version
import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

# Add the ga_sc directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'ga_sc'))


def test_version_race_data():
    """Test that version and race data is properly structured."""
    print("Testing version and race data structure...")

    # Test that all versions have data for all races
    versions = ["Wings of Liberty", "Heart of the Swarm", "Legacy of the Void"]
    races = ["Protoss", "Terran", "Zerg"]

    for version in versions:
        print(f"\nVersion: {version}")
        if version not in VERSION_RACE_UNITS:
            print(
                f"  ERROR: Version {version} not found in VERSION_RACE_UNITS")
            continue

        if version not in VERSION_RACE_BUILDINGS:
            print(
                f"  ERROR: Version {version} not found in VERSION_RACE_BUILDINGS")
            continue

        for race in races:
            units = VERSION_RACE_UNITS[version].get(race, [])
            buildings = VERSION_RACE_BUILDINGS[version].get(race, [])
            print(f"  {race}: {len(units)} units, {len(buildings)} buildings")

            # Check that we have some units and buildings
            if not units:
                print(f"    WARNING: No units for {race} in {version}")
            if not buildings:
                print(f"    WARNING: No buildings for {race} in {version}")

    print("\nTesting fallback data...")
    for race in races:
        fallback_units = RACE_UNITS.get(race, [])
        fallback_buildings = RACE_BUILDINGS.get(race, [])
        print(
            f"  {race} fallback: {len(fallback_units)} units, {len(fallback_buildings)} buildings")


def test_version_specific_units():
    """Test that different versions have different unit sets."""
    print("\nTesting version-specific unit differences...")

    # Check for version-specific units
    versions = ["Wings of Liberty", "Heart of the Swarm", "Legacy of the Void"]
    races = ["Protoss", "Terran", "Zerg"]

    for race in races:
        print(f"\nRace: {race}")
        all_units = set()
        version_units = {}

        for version in versions:
            units = VERSION_RACE_UNITS.get(version, {}).get(race, [])
            version_units[version] = set(units)
            all_units.update(units)

        # Check for version-specific units
        for version in versions:
            other_versions = [v for v in versions if v != version]
            version_specific = version_units[version] - \
                set().union(*[version_units[v] for v in other_versions])
            if version_specific:
                print(f"  {version}-specific units: {sorted(version_specific)}")


def test_version_specific_buildings():
    """Test that different versions have different building sets."""
    print("\nTesting version-specific building differences...")

    # Check for version-specific buildings
    versions = ["Wings of Liberty", "Heart of the Swarm", "Legacy of the Void"]
    races = ["Protoss", "Terran", "Zerg"]

    for race in races:
        print(f"\nRace: {race}")
        all_buildings = set()
        version_buildings = {}

        for version in versions:
            buildings = VERSION_RACE_BUILDINGS.get(version, {}).get(race, [])
            version_buildings[version] = set(buildings)
            all_buildings.update(buildings)

        # Check for version-specific buildings
        for version in versions:
            other_versions = [v for v in versions if v != version]
            version_specific = version_buildings[version] - set().union(
                *[version_buildings[v] for v in other_versions])
            if version_specific:
                print(
                    f"  {version}-specific buildings: {sorted(version_specific)}")


def main():
    """Main test function."""
    print("Testing Waypoints Table Combo Box Functionality")
    print("=" * 50)

    test_version_race_data()
    test_version_specific_units()
    test_version_specific_buildings()

    print("\n" + "=" * 50)
    print("Test completed!")

    # Test the data access pattern used in the delegates
    print("\nTesting delegate data access pattern...")
    version_name = "Legacy of the Void"
    race_name = "Protoss"

    # Test units access
    units = (VERSION_RACE_UNITS.get(version_name, {})
             .get(race_name, RACE_UNITS.get(race_name, [])))
    print(f"Units for {version_name} {race_name}: {len(units)} units")
    print(f"  First 5 units: {units[:5]}")

    # Test buildings access
    buildings = (VERSION_RACE_BUILDINGS.get(version_name, {})
                 .get(race_name, RACE_BUILDINGS.get(race_name, [])))
    print(
        f"Buildings for {version_name} {race_name}: {len(buildings)} buildings")
    print(f"  First 5 buildings: {buildings[:5]}")

    # Test fallback
    print("\nTesting fallback to race-specific data...")
    fake_version = "Fake Version"
    units_fallback = (VERSION_RACE_UNITS.get(fake_version, {})
                      .get(race_name, RACE_UNITS.get(race_name, [])))
    print(
        f"Units for {fake_version} {race_name} (fallback): {len(units_fallback)} units")


if __name__ == "__main__":
    main()
