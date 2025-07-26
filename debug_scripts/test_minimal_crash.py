#!/usr/bin/env python3
"""
Minimal test to reproduce the waypoint crash with better error handling.
"""

import sys
import traceback
import os
import signal
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer


def signal_handler(signum, frame):
    print(f"CRASH: Received signal {signum}")
    print("CRASH: Stack trace:")
    traceback.print_stack(frame)
    sys.exit(1)


def main():
    print("=== Minimal Waypoint Crash Test ===")

    # Set up signal handlers
    try:
        signal.signal(signal.SIGSEGV, signal_handler)
        signal.signal(signal.SIGABRT, signal_handler)
        signal.signal(signal.SIGFPE, signal_handler)
        signal.signal(signal.SIGILL, signal_handler)
    except:
        print("DEBUG: Could not set up signal handlers (Windows)")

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

        print("DEBUG: Creating version...")
        version = SC2Version("Wings of Liberty", "1.0.0")
        print("✓ Version created")

        print("DEBUG: Creating waypoints widget...")
        widget = WaypointsWidget()
        print("✓ Widget created")

        print("DEBUG: Initializing widget...")
        widget.initialize()
        print("✓ Widget initialized")

        print("DEBUG: Setting version and race...")
        widget.set_version(version)
        widget.set_race("Protoss")
        print("✓ Version and race set")

        print("DEBUG: Adding waypoints...")
        for i in range(2):
            widget._add_waypoint()
            print(f"  ✓ Added waypoint {i+1}")

        print("DEBUG: Showing widget...")
        widget.show()
        print("✓ Widget shown")

        print("DEBUG: Setting up timer...")
        timer = QTimer()
        timer.singleShot(1000, lambda: app.quit())

        print("DEBUG: About to start event loop...")
        print("DEBUG: This is where the crash happens...")

        # Add some debugging before the crash
        print(f"DEBUG: Widget visible: {widget.isVisible()}")
        print(
            f"DEBUG: Widget table exists: {widget.waypoints_table is not None}")
        if widget.waypoints_table:
            print(
                f"DEBUG: Table row count: {widget.waypoints_table.rowCount()}")
            print(
                f"DEBUG: Table column count: {widget.waypoints_table.columnCount()}")

        print("DEBUG: Starting event loop...")
        result = app.exec()
        print(f"DEBUG: Event loop finished with result: {result}")

        print("✓ Test completed successfully!")
        return 0

    except Exception as e:
        print(f"✗ Exception: {e}")
        print("\nFull traceback:")
        traceback.print_exc()
        return 1
    except SystemExit as e:
        print(f"DEBUG: SystemExit with code {e.code}")
        return e.code
    except:
        print("✗ Unknown error occurred")
        print("\nFull traceback:")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
