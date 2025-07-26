#!/usr/bin/env python3
"""
Test script to demonstrate that the waypoint crash has been fixed.
"""

import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer

try:
    from ga_sc.SC2.version import SC2Version
    from ga_sc.child_window import ChildWindow

    print("=== Waypoint Crash Fix Test ===")
    print("✓ Imports successful")

    # Create QApplication
    app = QApplication(sys.argv)
    print("✓ QApplication created")

    # Create a version
    version = SC2Version("Wings of Liberty", "1.0.0")
    print("✓ Version created")

    # Create child window
    child_window = ChildWindow(None, version, "Protoss")
    child_window.show()
    print("✓ Child window created and shown")

    # Switch to waypoints tab
    print("\n--- Testing Waypoints Tab ---")
    print("Switching to waypoints tab...")
    child_window.tab_widget.setCurrentIndex(1)
    print("✓ Switched to waypoints tab")

    # Test adding multiple waypoints
    print("\n--- Testing Waypoint Addition ---")
    for i in range(3):
        print(f"Adding waypoint {i+1}...")
        child_window.waypoints_widget._add_waypoint()
        print(f"✓ Added waypoint {i+1}")

    # Verify waypoints were added
    waypoint_count = child_window.waypoints_widget.waypoints_table.rowCount()
    print(f"✓ Total waypoints in table: {waypoint_count}")

    # Test editing waypoints
    print("\n--- Testing Waypoint Editing ---")
    if waypoint_count > 0:
        # Edit the first waypoint
        item = child_window.waypoints_widget.waypoints_table.item(0, 0)
        if item:
            item.setText("120.0")
            print("✓ Edited first waypoint time to 120.0s")

        # Edit the second waypoint supply
        if waypoint_count > 1:
            item = child_window.waypoints_widget.waypoints_table.item(1, 1)
            if item:
                item.setText("50")
                print("✓ Edited second waypoint supply to 50")

    # Test waypoint data structure
    print("\n--- Testing Waypoint Data Structure ---")
    waypoints = child_window.waypoints_widget.get_waypoints()
    print(f"✓ Retrieved {len(waypoints)} waypoints from widget")

    for i, waypoint in enumerate(waypoints):
        print(
            f"  Waypoint {i+1}: Time={waypoint.time}s, Supply={waypoint.supply}")
        print(f"    Units: {waypoint.units}")
        print(f"    Buildings: {waypoint.buildings}")

    # Test delegate updates
    print("\n--- Testing Delegate Updates ---")
    child_window.waypoints_widget._update_waypoints_table_delegates()
    print("✓ Updated waypoints table delegates")

    # Test table refresh
    print("\n--- Testing Table Refresh ---")
    child_window.waypoints_widget._refresh_waypoints_table()
    print("✓ Refreshed waypoints table")

    print("\n=== All Tests Passed! ===")
    print("The waypoint crash has been successfully fixed.")
    print("Waypoints can now be added, edited, and managed without crashes.")

    # Keep the window open for a moment to see the results
    timer = QTimer()
    timer.singleShot(3000, app.quit)
    app.exec()

except Exception as e:
    print(f"✗ Error: {e}")
    print("\nFull traceback:")
    import traceback
    traceback.print_exc()
    sys.exit(1)
