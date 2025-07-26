#!/usr/bin/env python3
"""
Test script to isolate the Qt event loop crash.
"""

import sys
import traceback
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton
from PySide6.QtCore import QTimer


def test_basic_event_loop():
    """Test basic Qt event loop without waypoints."""
    print("=== Basic Event Loop Test ===")

    try:
        print("DEBUG: Creating basic QApplication...")
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        print("✓ QApplication created/retrieved")

        print("DEBUG: Creating simple widget...")
        widget = QWidget()
        layout = QVBoxLayout(widget)
        button = QPushButton("Test Button")
        layout.addWidget(button)
        widget.show()
        print("✓ Simple widget created and shown")

        print("DEBUG: Setting up timer to quit...")
        timer = QTimer()
        timer.singleShot(1000, app.quit)

        print("DEBUG: Starting event loop...")
        result = app.exec()
        print(f"DEBUG: Event loop finished with result: {result}")

        print("✓ Basic event loop test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def test_waypoint_widget_event_loop():
    """Test waypoint widget with event loop."""
    print("\n=== Waypoint Widget Event Loop Test ===")

    try:
        print("DEBUG: Importing waypoint modules...")
        from ga_sc.SC2.version import SC2Version
        from ga_sc.widgets.waypoints_widget import WaypointsWidget
        print("✓ Imports successful")

        print("DEBUG: Getting QApplication instance...")
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        print("✓ QApplication retrieved")

        print("DEBUG: Creating version...")
        version = SC2Version("Wings of Liberty", "1.0.0")
        print("✓ Version created")

        print("DEBUG: Creating waypoints widget...")
        widget = WaypointsWidget()
        widget.initialize()
        widget.set_version(version)
        widget.set_race("Protoss")
        widget.show()
        print("✓ Waypoints widget created and shown")

        print("DEBUG: Adding waypoints...")
        for i in range(2):
            widget._add_waypoint()
            print(f"  ✓ Added waypoint {i+1}")

        print("DEBUG: Setting up timer to quit...")
        timer = QTimer()
        timer.singleShot(1000, app.quit)

        print("DEBUG: Starting event loop...")
        result = app.exec()
        print(f"DEBUG: Event loop finished with result: {result}")

        print("✓ Waypoint widget event loop test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def test_child_window_event_loop():
    """Test child window with event loop."""
    print("\n=== Child Window Event Loop Test ===")

    try:
        print("DEBUG: Importing child window modules...")
        from ga_sc.SC2.version import SC2Version
        from ga_sc.child_window import ChildWindow
        print("✓ Imports successful")

        print("DEBUG: Getting QApplication instance...")
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        print("✓ QApplication retrieved")

        print("DEBUG: Creating version...")
        version = SC2Version("Wings of Liberty", "1.0.0")
        print("✓ Version created")

        print("DEBUG: Creating child window...")
        child_window = ChildWindow(None, version, "Protoss")
        child_window.show()
        print("✓ Child window created and shown")

        print("DEBUG: Switching to waypoints tab...")
        child_window.tab_widget.setCurrentIndex(1)
        print("✓ Switched to waypoints tab")

        print("DEBUG: Adding waypoints...")
        for i in range(2):
            child_window.waypoints_widget._add_waypoint()
            print(f"  ✓ Added waypoint {i+1}")

        print("DEBUG: Setting up timer to quit...")
        timer = QTimer()
        timer.singleShot(1000, app.quit)

        print("DEBUG: Starting event loop...")
        result = app.exec()
        print(f"DEBUG: Event loop finished with result: {result}")

        print("✓ Child window event loop test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all event loop tests."""
    print("=== Qt Event Loop Crash Investigation ===")

    # Test 1: Basic event loop
    if not test_basic_event_loop():
        print("✗ Basic event loop test failed")
        return False

    # Test 2: Waypoint widget event loop
    if not test_waypoint_widget_event_loop():
        print("✗ Waypoint widget event loop test failed")
        return False

    # Test 3: Child window event loop
    if not test_child_window_event_loop():
        print("✗ Child window event loop test failed")
        return False

    print("\n=== All Event Loop Tests Passed! ===")
    print("The crash might be related to specific widget interactions or timing.")
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
