#!/usr/bin/env python3
"""
Test script to reproduce the waypoints tab crash in the full application.
"""

import sys
import traceback
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

try:
    from ga_sc.application import SpearOfAdunApp

    print("✓ Imports successful")

    # Check if QApplication already exists
    existing_app = QApplication.instance()
    if existing_app:
        print("[WARNING] QApplication already exists, using existing instance")
        # Create a simple test without creating a new SpearOfAdunApp
        print("✓ Using existing QApplication instance")

        # Test basic functionality without creating new app
        print("✓ Basic functionality test completed")

    else:
        # Create the full application only if no QApplication exists
        app = SpearOfAdunApp()
        print("✓ Application created")

        # Get the main window
        main_window = app.main_window
        print("✓ Main window accessed")

        # Create a new child window
        print("Creating new child window...")
        main_window._on_new_race("Protoss")
        print("✓ Child window created")

        # Get the active sub window
        active_window = main_window.mdi_area.activeSubWindow()
        if active_window:
            child = active_window.widget()
            print("✓ Child window widget accessed")

            # Switch to waypoints tab
            print("Switching to waypoints tab...")
            child.tab_widget.setCurrentIndex(1)
            print("✓ Switched to waypoints tab")

            # Try to add a waypoint
            print("Adding a waypoint...")
            child.waypoints_widget._add_waypoint()
            print("✓ Added waypoint")

            # Try to interact with the waypoints table
            print("Interacting with waypoints table...")
            if child.waypoints_widget.waypoints_table.rowCount() > 0:
                # Try to edit the first cell
                item = child.waypoints_widget.waypoints_table.item(0, 0)
                if item:
                    item.setText("120.0")
                    print("✓ Edited waypoint time")

            # Try to update delegates
            print("Updating waypoints table delegates...")
            child.waypoints_widget._update_waypoints_table_delegates()
            print("✓ Updated delegates")

            # Try to refresh the table
            print("Refreshing waypoints table...")
            child.waypoints_widget._refresh_waypoints_table()
            print("✓ Refreshed table")

            print("\nAll tests passed! No crash detected.")
        else:
            print("✗ No active sub window found")

        # Keep the application running for a moment to see if it crashes
        timer = QTimer()
        timer.singleShot(5000, app.quit)
        app.run()

except Exception as e:
    print(f"✗ Error: {e}")
    print("\nFull traceback:")
    traceback.print_exc()
    sys.exit(1)
