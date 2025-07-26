#!/usr/bin/env python3
"""
Test script to isolate the exact cause of the waypoint crash during event loop.
"""

import sys
import traceback
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout
from PySide6.QtCore import QTimer


def test_waypoint_widget_basic():
    """Test waypoint widget without event loop."""
    print("=== Waypoint Widget Basic Test ===")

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

        print("DEBUG: Testing table operations...")
        widget._refresh_waypoints_table()
        widget._update_waypoints_table_delegates()
        print("✓ Table operations completed")

        print("✓ Waypoint widget basic test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def test_waypoint_widget_show():
    """Test waypoint widget with show() but no event loop."""
    print("\n=== Waypoint Widget Show Test ===")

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

        print("DEBUG: Testing table operations after show...")
        widget._refresh_waypoints_table()
        widget._update_waypoints_table_delegates()
        print("✓ Table operations completed after show")

        print("✓ Waypoint widget show test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def test_waypoint_widget_short_event_loop():
    """Test waypoint widget with very short event loop."""
    print("\n=== Waypoint Widget Short Event Loop Test ===")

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

        print("DEBUG: Setting up very short timer...")
        timer = QTimer()
        timer.singleShot(100, app.quit)  # Very short delay

        print("DEBUG: Starting event loop...")
        result = app.exec()
        print(f"DEBUG: Event loop finished with result: {result}")

        print("✓ Waypoint widget short event loop test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def test_waypoint_widget_without_delegates():
    """Test waypoint widget without setting up delegates."""
    print("\n=== Waypoint Widget Without Delegates Test ===")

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
        # Don't set version and race to avoid delegate setup
        print("✓ Waypoints widget created (no delegates)")

        print("DEBUG: Adding waypoints...")
        for i in range(2):
            widget._add_waypoint()
            print(f"  ✓ Added waypoint {i+1}")

        print("DEBUG: Showing widget...")
        widget.show()
        print("✓ Widget shown")

        print("DEBUG: Setting up timer...")
        timer = QTimer()
        timer.singleShot(500, app.quit)

        print("DEBUG: Starting event loop...")
        result = app.exec()
        print(f"DEBUG: Event loop finished with result: {result}")

        print("✓ Waypoint widget without delegates test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all isolation tests."""
    print("=== Waypoint Crash Isolation Tests ===")

    # Test 1: Basic waypoint widget operations
    if not test_waypoint_widget_basic():
        print("✗ Basic waypoint widget test failed")
        return False

    # Test 2: Waypoint widget with show()
    if not test_waypoint_widget_show():
        print("✗ Waypoint widget show test failed")
        return False

    # Test 3: Waypoint widget with very short event loop
    if not test_waypoint_widget_short_event_loop():
        print("✗ Waypoint widget short event loop test failed")
        return False

    # Test 4: Waypoint widget without delegates
    if not test_waypoint_widget_without_delegates():
        print("✗ Waypoint widget without delegates test failed")
        return False

    print("\n=== All Isolation Tests Passed! ===")
    print("The crash might be related to specific delegate interactions or timing.")
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
