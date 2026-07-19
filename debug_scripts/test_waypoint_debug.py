#!/usr/bin/env python3
"""
Debug test script to identify where the waypoint crash might be occurring.
"""

import sys
import traceback
import signal
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer, QObject, Signal


class DebugApp(QObject):
    """Debug application wrapper to catch crashes."""

    app_about_to_quit = Signal()

    def __init__(self):
        super().__init__()
        self.app = QApplication(sys.argv)
        self.app.aboutToQuit.connect(self._on_about_to_quit)

    def _on_about_to_quit(self):
        print("DEBUG: Application about to quit")
        self.app_about_to_quit.emit()


def signal_handler(signum, frame):
    print(f"DEBUG: Received signal {signum}")
    traceback.print_stack(frame)
    sys.exit(1)


def main():
    print("=== Waypoint Debug Test ===")

    # Set up signal handlers for debugging
    try:
        signal.signal(signal.SIGSEGV, signal_handler)
        signal.signal(signal.SIGABRT, signal_handler)
    except:
        print("DEBUG: Could not set up signal handlers (Windows)")

    try:
        print("DEBUG: Importing modules...")
        from ga_sc.sc2.version import SC2Version
        from ga_sc.child_window import ChildWindow
        print("✓ Imports successful")

        print("DEBUG: Creating debug app...")
        debug_app = DebugApp()
        app = debug_app.app
        print("✓ QApplication created")

        print("DEBUG: Creating version...")
        version = SC2Version("Wings of Liberty", "1.0.0")
        print("✓ Version created")

        print("DEBUG: Creating child window...")
        child_window = ChildWindow(None, version, "Protoss")
        print("✓ Child window created")

        print("DEBUG: Showing child window...")
        child_window.show()
        print("✓ Child window shown")

        print("DEBUG: Switching to waypoints tab...")
        child_window.tab_widget.setCurrentIndex(1)
        print("✓ Switched to waypoints tab")

        print("DEBUG: Adding waypoints...")
        for i in range(3):
            print(f"  Adding waypoint {i+1}...")
            child_window.waypoints_widget._add_waypoint()
            print(f"  ✓ Added waypoint {i+1}")

        print("DEBUG: Testing waypoint editing...")
        waypoint_count = child_window.waypoints_widget.waypoints_table.rowCount()
        print(f"  Total waypoints: {waypoint_count}")

        if waypoint_count > 0:
            item = child_window.waypoints_widget.waypoints_table.item(0, 0)
            if item:
                item.setText("120.0")
                print("  ✓ Edited first waypoint")

        print("DEBUG: Testing delegate updates...")
        child_window.waypoints_widget._update_waypoints_table_delegates()
        print("✓ Updated delegates")

        print("DEBUG: Testing table refresh...")
        child_window.waypoints_widget._refresh_waypoints_table()
        print("✓ Refreshed table")

        print("DEBUG: Testing waypoint data retrieval...")
        waypoints = child_window.waypoints_widget.get_waypoints()
        print(f"✓ Retrieved {len(waypoints)} waypoints")

        print("DEBUG: Testing data serialization...")
        data = child_window.waypoints_widget.get_data()
        print("✓ Retrieved waypoint data")

        print("DEBUG: Testing data deserialization...")
        child_window.waypoints_widget.set_data(data)
        print("✓ Set waypoint data")

        print("\n=== All Core Tests Passed! ===")
        print("DEBUG: About to start application event loop...")

        # Use a timer to quit after a short delay
        timer = QTimer()
        timer.singleShot(2000, lambda: app.quit())

        print("DEBUG: Starting event loop...")
        result = app.exec()
        print(f"DEBUG: Event loop finished with result: {result}")

        print("DEBUG: About to clean up...")
        child_window.close()
        print("DEBUG: Child window closed")

        print("DEBUG: Test completed successfully")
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
