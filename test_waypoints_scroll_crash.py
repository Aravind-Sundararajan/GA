#!/usr/bin/env python3
"""
Test for waypoints widget scroll crash issue.
"""

from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton, QHBoxLayout
from PySide6.QtCore import QTimer
import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    # Import and create waypoints widget
    print("Importing waypoints widget...")
    from ga_sc.ui.waypoints_widget import WaypointsWidget
    from ga_sc.SC2.version import SC2Version

    app = QApplication(sys.argv)

    # Create main window
    window = QMainWindow()
    window.setWindowTitle("Waypoints Scroll Crash Test")
    window.resize(800, 600)

    # Create central widget
    central_widget = QWidget()
    window.setCentralWidget(central_widget)
    layout = QVBoxLayout(central_widget)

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

    # Add some waypoints to make scrolling necessary
    print("\n=== Adding Waypoints for Scrolling Test ===")
    for i in range(10):
        widget._add_waypoint()
        print(f"Added waypoint {i+1}")

    print(f"Total waypoints: {len(widget.waypoints)}")

    # Add buttons for testing
    button_layout = QHBoxLayout()

    def test_scroll_to_delegates():
        print("\n=== Testing Scroll to Delegate Columns ===")
        print("Scrolling to view Units and Buildings columns...")
        # Scroll to the right to show delegate columns
        widget.waypoints_table.scrollToItem(
            widget.waypoints_table.item(0, 2))  # Scroll to Units column
        print("✅ Scrolled to Units column")

        # Wait a bit, then scroll to Buildings column
        QTimer.singleShot(1000, lambda: scroll_to_buildings())

    def scroll_to_buildings():
        print("Scrolling to Buildings column...")
        widget.waypoints_table.scrollToItem(
            widget.waypoints_table.item(0, 3))  # Scroll to Buildings column
        print("✅ Scrolled to Buildings column")
        print("✅ Scroll test completed - if no crash, the paint method fix worked!")

    def test_double_click_delegates():
        print("\n=== Testing Double-Click on Delegate Cells ===")
        print("Double-clicking on Units cell...")
        # Simulate double-click on first row, Units column
        widget.waypoints_table.editItem(widget.waypoints_table.item(0, 2))
        print("✅ Double-click test completed")

    # Create test buttons
    scroll_btn = QPushButton("Test Scroll to Delegates")
    scroll_btn.clicked.connect(test_scroll_to_delegates)
    button_layout.addWidget(scroll_btn)

    double_click_btn = QPushButton("Test Double-Click Delegates")
    double_click_btn.clicked.connect(test_double_click_delegates)
    button_layout.addWidget(double_click_btn)

    layout.addLayout(button_layout)
    layout.addWidget(widget)

    window.show()
    print("\n=== Manual Testing Instructions ===")
    print("1. The window should show with 10 waypoints")
    print("2. Try scrolling horizontally to view the Units and Buildings columns")
    print("3. Try double-clicking on cells in the Units or Buildings columns")
    print("4. If no crash occurs, the paint method fix worked!")
    print("5. Close the window when done testing")

    print("\nStarting event loop...")
    app.exec()
    print("Exiting...")
