#!/usr/bin/env python3
"""
Test script to reproduce the waypoints tab crash with actual interaction.
"""

import sys
import traceback
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer

try:
    from ga_sc.sc2.version import SC2Version
    from ga_sc.child_window import ChildWindow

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
    print("Switching to waypoints tab...")
    child_window.tab_widget.setCurrentIndex(1)
    print("✓ Switched to waypoints tab")

    # Try to add a waypoint
    print("Adding a waypoint...")
    child_window.waypoints_widget._add_waypoint()
    print("✓ Added waypoint")

    # Try to interact with the waypoints table
    print("Interacting with waypoints table...")
    if child_window.waypoints_widget.waypoints_table.rowCount() > 0:
        # Try to edit the first cell
        item = child_window.waypoints_widget.waypoints_table.item(0, 0)
        if item:
            item.setText("120.0")
            print("✓ Edited waypoint time")

    # Try to update delegates
    print("Updating waypoints table delegates...")
    child_window.waypoints_widget._update_waypoints_table_delegates()
    print("✓ Updated delegates")

    # Try to refresh the table
    print("Refreshing waypoints table...")
    child_window.waypoints_widget._refresh_waypoints_table()
    print("✓ Refreshed table")

    print("\nAll tests passed! No crash detected.")

    # Keep the window open for a moment to see if it crashes
    timer = QTimer()
    timer.singleShot(2000, app.quit)
    app.exec()

except Exception as e:
    print(f"✗ Error: {e}")
    print("\nFull traceback:")
    traceback.print_exc()
    sys.exit(1)
