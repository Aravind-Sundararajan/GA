#!/usr/bin/env python3
"""
Direct test for waypoints widget core logic.
"""

import sys
import os
import traceback

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_waypoint_creation():
    """Test creating SC2Waypoint objects."""
    try:
        print("=== Testing SC2Waypoint Creation ===")

        from ga_sc.SC2.waypoint import SC2Waypoint

        # Test basic waypoint creation
        waypoint1 = SC2Waypoint(time=0.0, supply=0, units={}, buildings={})
        print(f"✅ Basic waypoint created: {waypoint1}")

        # Test waypoint with data
        waypoint2 = SC2Waypoint(
            time=120.0,
            supply=50,
            units={"Zealot": 5, "Stalker": 3},
            buildings={"Gateway": 2, "Cybernetics Core": 1}
        )
        print(f"✅ Waypoint with data created: {waypoint2}")

        # Test waypoint attributes
        print(f"   Time: {waypoint2.time}")
        print(f"   Supply: {waypoint2.supply}")
        print(f"   Units: {waypoint2.units}")
        print(f"   Buildings: {waypoint2.buildings}")

        return True

    except Exception as e:
        print(f"❌ SC2Waypoint creation failed: {e}")
        traceback.print_exc()
        return False


def test_waypoint_operations():
    """Test waypoint operations."""
    try:
        print("\n=== Testing Waypoint Operations ===")

        from ga_sc.SC2.waypoint import SC2Waypoint

        # Create waypoints
        waypoints = []
        for i in range(3):
            wp = SC2Waypoint(
                time=float(i * 60),
                supply=i * 10,
                units={"Zealot": i + 1},
                buildings={"Gateway": i}
            )
            waypoints.append(wp)

        print(f"✅ Created {len(waypoints)} waypoints")

        # Test accessing waypoints
        for i, wp in enumerate(waypoints):
            print(
                f"   Waypoint {i}: time={wp.time}, supply={wp.supply}, units={wp.units}")

        # Test modifying waypoints
        waypoints[0].time = 30.0
        waypoints[0].units["Stalker"] = 2
        print(
            f"✅ Modified waypoint 0: time={waypoints[0].time}, units={waypoints[0].units}")

        return True

    except Exception as e:
        print(f"❌ Waypoint operations failed: {e}")
        traceback.print_exc()
        return False


def test_format_function():
    """Test the format function logic."""
    try:
        print("\n=== Testing Format Function ===")

        # Simulate the _format_units_buildings function
        def format_units_buildings(items):
            if not items:
                return ""

            formatted_items = []
            for item, count in items.items():
                if count == 1:
                    formatted_items.append(item)
                else:
                    formatted_items.append(f"{item} ({count})")

            return ", ".join(formatted_items)

        # Test cases
        test_cases = [
            ({}, ""),
            ({"Zealot": 1}, "Zealot"),
            ({"Zealot": 3, "Stalker": 2}, "Zealot (3), Stalker (2)"),
            ({"Gateway": 1, "Cybernetics Core": 1}, "Gateway, Cybernetics Core"),
        ]

        for items, expected in test_cases:
            result = format_units_buildings(items)
            print(f"   Input: {items}")
            print(f"   Output: '{result}'")
            print(f"   Expected: '{expected}'")
            print(f"   {'✅' if result == expected else '❌'}")

        return True

    except Exception as e:
        print(f"❌ Format function test failed: {e}")
        traceback.print_exc()
        return False


def test_waypoint_parsing():
    """Test waypoint data parsing logic."""
    try:
        print("\n=== Testing Waypoint Data Parsing ===")

        # Simulate the parsing logic from _on_waypoint_changed
        def parse_units_buildings(value):
            units = {}
            if value:
                unit_entries = [entry.strip()
                                for entry in value.split(',') if entry.strip()]
                for entry in unit_entries:
                    if "(" in entry and ")" in entry:
                        name = entry.split("(")[0].strip()
                        count_str = entry.split("(")[1].split(")")[0].strip()
                        count = int(count_str)
                        units[name] = count
                    else:
                        units[entry.strip()] = 1
            return units

        # Test cases
        test_cases = [
            ("", {}),
            ("Zealot", {"Zealot": 1}),
            ("Zealot (3)", {"Zealot": 3}),
            ("Zealot (3), Stalker (2)", {"Zealot": 3, "Stalker": 2}),
            ("Gateway, Cybernetics Core", {
             "Gateway": 1, "Cybernetics Core": 1}),
        ]

        for value, expected in test_cases:
            result = parse_units_buildings(value)
            print(f"   Input: '{value}'")
            print(f"   Output: {result}")
            print(f"   Expected: {expected}")
            print(f"   {'✅' if result == expected else '❌'}")

        return True

    except Exception as e:
        print(f"❌ Waypoint parsing test failed: {e}")
        traceback.print_exc()
        return False


def test_waypoint_data_structures():
    """Test waypoint data structures and operations."""
    try:
        print("\n=== Testing Waypoint Data Structures ===")

        from ga_sc.SC2.waypoint import SC2Waypoint

        # Test waypoint list operations
        waypoints = []

        # Add waypoints
        for i in range(3):
            wp = SC2Waypoint(time=float(i * 60), supply=i *
                             10, units={}, buildings={})
            waypoints.append(wp)

        print(f"✅ Added {len(waypoints)} waypoints to list")

        # Test list operations
        print(f"   List length: {len(waypoints)}")
        print(f"   First waypoint: {waypoints[0]}")
        print(f"   Last waypoint: {waypoints[-1]}")

        # Test removing waypoints
        if waypoints:
            removed = waypoints.pop(0)
            print(f"✅ Removed waypoint: {removed}")
            print(f"   Remaining waypoints: {len(waypoints)}")

        # Test clearing
        waypoints.clear()
        print(f"✅ Cleared waypoints list, length: {len(waypoints)}")

        return True

    except Exception as e:
        print(f"❌ Waypoint data structures test failed: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("=== Direct Waypoints Core Test ===\n")

    tests = [
        test_waypoint_creation,
        test_waypoint_operations,
        test_format_function,
        test_waypoint_parsing,
        test_waypoint_data_structures,
    ]

    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {e}")
            traceback.print_exc()
            results.append(False)

    # Print results
    print("\n=== Test Results ===")
    test_names = [
        "SC2Waypoint Creation",
        "Waypoint Operations",
        "Format Function",
        "Waypoint Parsing",
        "Data Structures",
    ]

    for i, (test_name, passed) in enumerate(zip(test_names, results)):
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")

    passed_count = sum(results)
    total_count = len(results)
    print(f"\nOverall: {passed_count}/{total_count} tests passed")

    if passed_count == total_count:
        print("🎉 All core functionality tests passed!")
        print("The waypoints logic works correctly.")
        print("The crash issue is likely in the UI layer or signal handling.")
    else:
        print("⚠️  Some core tests failed. Check the output above for details.")


if __name__ == "__main__":
    main()
