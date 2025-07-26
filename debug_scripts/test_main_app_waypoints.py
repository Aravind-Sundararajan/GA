#!/usr/bin/env python3
"""
Test script to reproduce the waypoints tab crash in main application context.
"""

import sys
import traceback
from PySide6.QtWidgets import QApplication, QMdiArea, QMdiSubWindow
from PySide6.QtCore import QTimer

try:
    from ga_sc.SC2.version import SC2Version
    from ga_sc.child_window import ChildWindow

    print("✓ Imports successful")

    # Create QApplication
    app = QApplication(sys.argv)
    print("✓ QApplication created")

    # Create MDI area (like in main window)
    mdi_area = QMdiArea()
    print("✓ MDI area created")

    # Create a version
    version = SC2Version("Wings of Liberty", "1.0.0")
    print("✓ Version created")

    # Create child window with MDI area as parent (like in main window)
    child = ChildWindow(mdi_area, version, "Protoss")
    sub_window = mdi_area.addSubWindow(child)
    sub_window.setWindowTitle(f"New Protoss Build Order - {version.name}")
    sub_window.show()
    print("✓ Child window created in MDI area")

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

    # Keep the window open for a moment to see if it crashes
    timer = QTimer()
    timer.singleShot(3000, app.quit)
    app.exec()

except Exception as e:
    print(f"✗ Error: {e}")
    print("\nFull traceback:")
    traceback.print_exc()
    sys.exit(1)
