#!/usr/bin/env python3
"""
Simple test script to isolate the waypoint crash without using event loop.
"""

import sys
import traceback


def test_waypoint_operations():
    """Test waypoint operations without GUI event loop."""
    print("=== Simple Waypoint Test ===")

    try:
        print("DEBUG: Importing modules...")
        from ga_sc.SC2.version import SC2Version
        from ga_sc.SC2.waypoint import SC2Waypoint
        from ga_sc.widgets.waypoints_widget import WaypointsWidget
        print("✓ Imports successful")

        print("DEBUG: Creating version...")
        version = SC2Version("Wings of Liberty", "1.0.0")
        print("✓ Version created")

        print("DEBUG: Creating waypoint directly...")
        waypoint = SC2Waypoint(
            time=120.0,
            supply=50,
            units={"Zealot": 4, "Stalker": 2},
            buildings={"Gateway": 2, "Cybernetics Core": 1}
        )
        print("✓ Waypoint created directly")

        print("DEBUG: Testing waypoint operations...")
        print(f"  Time: {waypoint.time}")
        print(f"  Supply: {waypoint.supply}")
        print(f"  Units: {waypoint.units}")
        print(f"  Buildings: {waypoint.buildings}")

        print("DEBUG: Testing waypoint methods...")
        waypoint.add_unit("Sentry", 1)
        waypoint.add_building("Forge", 1)
        print("✓ Waypoint methods work")

        print("DEBUG: Testing waypoint serialization...")
        waypoint_dict = waypoint.to_dict()
        print("✓ Waypoint serialized")

        print("DEBUG: Testing waypoint deserialization...")
        waypoint2 = SC2Waypoint.from_dict(waypoint_dict)
        print("✓ Waypoint deserialized")

        print("DEBUG: Creating waypoints widget...")
        from PySide6.QtWidgets import QApplication
        app = QApplication(sys.argv)

        widget = WaypointsWidget()
        print("✓ Waypoints widget created")

        print("DEBUG: Initializing widget...")
        widget.initialize()
        print("✓ Widget initialized")

        print("DEBUG: Setting version and race...")
        widget.set_version(version)
        widget.set_race("Protoss")
        print("✓ Version and race set")

        print("DEBUG: Adding waypoints to widget...")
        for i in range(3):
            widget._add_waypoint()
            print(f"  ✓ Added waypoint {i+1}")

        print("DEBUG: Testing widget data operations...")
        data = widget.get_data()
        print("✓ Got widget data")

        widget.set_data(data)
        print("✓ Set widget data")

        waypoints = widget.get_waypoints()
        print(f"✓ Got {len(waypoints)} waypoints from widget")

        print("DEBUG: Testing delegate updates...")
        widget._update_waypoints_table_delegates()
        print("✓ Updated delegates")

        print("DEBUG: Testing table refresh...")
        widget._refresh_waypoints_table()
        print("✓ Refreshed table")

        print("\n=== All Tests Passed! ===")
        print("The waypoint operations work correctly without event loop.")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        print("\nFull traceback:")
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_waypoint_operations()
    sys.exit(0 if success else 1)
