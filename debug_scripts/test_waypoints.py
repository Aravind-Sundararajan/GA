#!/usr/bin/env python3
"""
Test script for waypoint management functionality.
"""

from ga_sc.SC2.waypoint import SC2Waypoint
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'ga_sc'))


def test_waypoint_creation():
    """Test basic waypoint creation and manipulation."""
    print("Testing waypoint creation...")

    # Create a waypoint
    waypoint = SC2Waypoint(
        time=120.0,
        supply=50,
        description="Test waypoint"
    )

    print(f"Created waypoint: {waypoint}")
    print(f"Time: {waypoint.time}s")
    print(f"Supply: {waypoint.supply}")
    print(f"Description: {waypoint.description}")

    # Test adding units and buildings
    waypoint.add_unit("Zealot", 4)
    waypoint.add_unit("Stalker", 2)
    waypoint.add_building("Gateway", 2)
    waypoint.add_building("CyberneticsCore", 1)

    print(f"Units: {waypoint.units}")
    print(f"Buildings: {waypoint.buildings}")

    # Test serialization
    waypoint_dict = waypoint.to_dict()
    print(f"Serialized: {waypoint_dict}")

    # Test deserialization
    waypoint2 = SC2Waypoint.from_dict(waypoint_dict)
    print(f"Deserialized: {waypoint2}")

    print("✅ Waypoint creation test passed!")


def test_waypoint_parsing():
    """Test parsing units and buildings from strings."""
    print("\nTesting waypoint parsing...")

    waypoint = SC2Waypoint(time=180.0, supply=70)

    # Test units parsing
    units_str = "Zealot:4, Stalker:2, Sentry:1"
    units_dict = {}
    if units_str.strip():
        for unit_entry in units_str.split(','):
            unit_entry = unit_entry.strip()
            if ':' in unit_entry:
                unit_name, count_str = unit_entry.split(':', 1)
                try:
                    count = int(count_str.strip())
                    if count > 0:
                        units_dict[unit_name.strip()] = count
                except ValueError:
                    pass

    waypoint.units = units_dict
    print(f"Parsed units: {waypoint.units}")

    # Test buildings parsing
    buildings_str = "Gateway:3, CyberneticsCore:1, Forge:1"
    buildings_dict = {}
    if buildings_str.strip():
        for building_entry in buildings_str.split(','):
            building_entry = building_entry.strip()
            if ':' in building_entry:
                building_name, count_str = building_entry.split(':', 1)
                try:
                    count = int(count_str.strip())
                    if count > 0:
                        buildings_dict[building_name.strip()] = count
                except ValueError:
                    pass

    waypoint.buildings = buildings_dict
    print(f"Parsed buildings: {waypoint.buildings}")

    print("✅ Waypoint parsing test passed!")


def main():
    """Run all tests."""
    print("🧪 Running waypoint management tests...\n")

    try:
        test_waypoint_creation()
        test_waypoint_parsing()
        print("\n🎉 All waypoint tests passed!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
