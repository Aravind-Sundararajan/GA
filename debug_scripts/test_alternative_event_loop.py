#!/usr/bin/env python3
"""
Test script to try alternative event loop approaches to avoid the crash.
"""

import sys
import traceback
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer, QEventLoop


def test_process_events_approach():
    """Test using processEvents instead of exec()."""
    print("=== Process Events Approach Test ===")

    try:
        print("DEBUG: Importing modules...")
        from ga_sc.SC2.version import SC2Version
        from ga_sc.widgets.waypoints_widget import WaypointsWidget
        print("✓ Imports successful")

        print("DEBUG: Creating QApplication...")
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        print("✓ QApplication ready")

        print("DEBUG: Creating waypoints widget...")
        widget = WaypointsWidget()
        widget.initialize()
        widget.set_version(SC2Version("Wings of Liberty", "1.0.0"))
        widget.set_race("Protoss")
        print("✓ Waypoints widget created")

        print("DEBUG: Adding waypoints...")
        for i in range(2):
            widget._add_waypoint()
            print(f"  ✓ Added waypoint {i+1}")

        print("DEBUG: Showing widget...")
        widget.show()
        print("✓ Widget shown")

        print("DEBUG: Using processEvents instead of exec()...")
        for i in range(10):  # Process events for 10 iterations
            app.processEvents()
            print(f"  ✓ Processed events iteration {i+1}")

        print("✓ Process events approach test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def test_event_loop_approach():
    """Test using QEventLoop instead of app.exec()."""
    print("\n=== Event Loop Approach Test ===")

    try:
        print("DEBUG: Importing modules...")
        from ga_sc.SC2.version import SC2Version
        from ga_sc.widgets.waypoints_widget import WaypointsWidget
        print("✓ Imports successful")

        print("DEBUG: Creating QApplication...")
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        print("✓ QApplication ready")

        print("DEBUG: Creating waypoints widget...")
        widget = WaypointsWidget()
        widget.initialize()
        widget.set_version(SC2Version("Wings of Liberty", "1.0.0"))
        widget.set_race("Protoss")
        print("✓ Waypoints widget created")

        print("DEBUG: Adding waypoints...")
        for i in range(2):
            widget._add_waypoint()
            print(f"  ✓ Added waypoint {i+1}")

        print("DEBUG: Showing widget...")
        widget.show()
        print("✓ Widget shown")

        print("DEBUG: Using QEventLoop...")
        loop = QEventLoop()
        timer = QTimer()
        timer.singleShot(500, loop.quit)

        print("DEBUG: Starting event loop...")
        loop.exec()
        print("✓ Event loop finished")

        print("✓ Event loop approach test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def test_no_show_approach():
    """Test without showing the widget."""
    print("\n=== No Show Approach Test ===")

    try:
        print("DEBUG: Importing modules...")
        from ga_sc.SC2.version import SC2Version
        from ga_sc.widgets.waypoints_widget import WaypointsWidget
        print("✓ Imports successful")

        print("DEBUG: Creating QApplication...")
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        print("✓ QApplication ready")

        print("DEBUG: Creating waypoints widget...")
        widget = WaypointsWidget()
        widget.initialize()
        widget.set_version(SC2Version("Wings of Liberty", "1.0.0"))
        widget.set_race("Protoss")
        print("✓ Waypoints widget created")

        print("DEBUG: Adding waypoints...")
        for i in range(2):
            widget._add_waypoint()
            print(f"  ✓ Added waypoint {i+1}")

        print("DEBUG: NOT showing widget...")
        # Don't call widget.show()
        print("✓ Widget not shown")

        print("DEBUG: Setting up timer...")
        timer = QTimer()
        timer.singleShot(500, app.quit)

        print("DEBUG: Starting event loop...")
        result = app.exec()
        print(f"DEBUG: Event loop finished with result: {result}")

        print("✓ No show approach test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all alternative approaches."""
    print("=== Alternative Event Loop Approaches ===")

    # Test 1: Process events approach
    if not test_process_events_approach():
        print("✗ Process events approach failed")
        return False

    # Test 2: Event loop approach
    if not test_event_loop_approach():
        print("✗ Event loop approach failed")
        return False

    # Test 3: No show approach
    if not test_no_show_approach():
        print("✗ No show approach failed")
        return False

    print("\n=== All Alternative Approaches Passed! ===")
    print("The crash is specifically related to showing the widget with exec().")
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
