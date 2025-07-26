#!/usr/bin/env python3
"""
Minimal test for waypoints widget crash issue.
"""

from PySide6.QtWidgets import QApplication
import sys
import os
import traceback

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


if __name__ == "__main__":

    # Import and create waypoints widget
    print("Importing waypoints widget...")
    from ga_sc.ui.waypoints_widget import WaypointsWidget
    from ga_sc.SC2.version import SC2Version

    app = QApplication(sys.argv)
    print("Creating waypoints widget...")
    widget = WaypointsWidget()
    widget.show()

    print("Initializing waypoints widget...")
    widget.initialize()

    # Set up default version and race for delegates
    print("Setting up default version and race...")
    legacy_version = SC2Version("Legacy of the Void", "3.0.0")
    widget.set_version(legacy_version)
    widget.set_race("Protoss")
    print("✅ Set version: Legacy of the Void (3.0.0)")
    print("✅ Set race: Protoss")

    # Test adding a waypoint
    print("\n=== Testing Add Waypoint ===")
    initial_count = len(widget.waypoints)
    print(f"Initial waypoint count: {initial_count}")

    print("Calling _add_waypoint()...")
    widget._add_waypoint()

    new_count = len(widget.waypoints)
    print(f"New waypoint count: {new_count}")

    if new_count > initial_count:
        print("✅ Waypoint added successfully!")
        print(f"   Added waypoint: {widget.waypoints[-1]}")
    else:
        print("❌ Waypoint not added")

    print("\n✅ Test completed successfully!")
    app.exec()
    print("Exiting...")
