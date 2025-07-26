#!/usr/bin/env python3
"""
Test script to reproduce the waypoints tab crash.
"""

import sys
import traceback
from PySide6.QtWidgets import QApplication

try:
    from ga_sc.SC2.version import SC2Version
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
    print("✓ Child window created")

    # Try to switch to waypoints tab (index 1)
    print("Attempting to switch to waypoints tab...")
    child_window.tab_widget.setCurrentIndex(1)
    print("✓ Successfully switched to waypoints tab")

    print("\nAll tests passed! No crash detected.")

except Exception as e:
    print(f"✗ Error: {e}")
    print("\nFull traceback:")
    traceback.print_exc()
    sys.exit(1)
