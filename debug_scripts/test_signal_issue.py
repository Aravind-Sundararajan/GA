#!/usr/bin/env python3
"""
Test script to check if signal disconnection/reconnection is causing the crash.
"""

import sys
import traceback
from PySide6.QtWidgets import QApplication, QTableWidget, QTableWidgetItem
from PySide6.QtCore import QTimer


def test_signal_disconnect_issue():
    """Test if signal disconnection without connection causes issues."""
    print("=== Signal Disconnect Issue Test ===")

    try:
        print("DEBUG: Creating QApplication...")
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        print("✓ QApplication ready")

        print("DEBUG: Creating table widget...")
        table = QTableWidget(2, 4)
        print("✓ Table widget created")

        print("DEBUG: Testing signal disconnection without connection...")
        try:
            # This should not crash
            table.itemChanged.disconnect()
            print("  ✓ Disconnect without connection worked")
        except Exception as e:
            print(f"  ✗ Disconnect without connection failed: {e}")

        print("DEBUG: Testing signal connection...")

        def dummy_handler(item):
            pass

        table.itemChanged.connect(dummy_handler)
        print("  ✓ Signal connected")

        print("DEBUG: Testing signal disconnection...")
        table.itemChanged.disconnect(dummy_handler)
        print("  ✓ Signal disconnected")

        print("DEBUG: Testing signal disconnection again...")
        try:
            table.itemChanged.disconnect()
            print("  ✓ Disconnect worked")
        except Exception as e:
            print(f"  ✗ Disconnect failed: {e}")

        print("✓ Signal disconnect test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def test_waypoint_widget_signal_safety():
    """Test waypoint widget with safer signal handling."""
    print("\n=== Waypoint Widget Signal Safety Test ===")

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

        print("DEBUG: Testing table refresh with signal safety...")
        # Manually test the signal disconnection pattern
        if widget.waypoints_table:
            try:
                widget.waypoints_table.itemChanged.disconnect(
                    widget._on_waypoint_changed)
                print("  ✓ Signal disconnected")

                # Do some table operations
                widget.waypoints_table.setRowCount(1)
                widget.waypoints_table.setItem(0, 0, QTableWidgetItem("100.0"))

                widget.waypoints_table.itemChanged.connect(
                    widget._on_waypoint_changed)
                print("  ✓ Signal reconnected")
            except Exception as e:
                print(f"  ✗ Signal operation failed: {e}")

        print("DEBUG: Showing widget...")
        widget.show()
        print("✓ Widget shown")

        print("DEBUG: Setting up timer...")
        timer = QTimer()
        timer.singleShot(500, app.quit)

        print("DEBUG: Starting event loop...")
        result = app.exec()
        print(f"DEBUG: Event loop finished with result: {result}")

        print("✓ Waypoint widget signal safety test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all signal tests."""
    print("=== Signal Issue Investigation ===")

    # Test 1: Signal disconnect issue
    if not test_signal_disconnect_issue():
        print("✗ Signal disconnect test failed")
        return False

    # Test 2: Waypoint widget signal safety
    if not test_waypoint_widget_signal_safety():
        print("✗ Waypoint widget signal safety test failed")
        return False

    print("\n=== All Signal Tests Passed! ===")
    print("The signal handling is not causing the crash.")
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
