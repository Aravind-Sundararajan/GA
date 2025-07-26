#!/usr/bin/env python3
"""
Test waypoints widget WITHOUT delegates to isolate the crash.
"""

from PySide6.QtWidgets import QApplication
import sys
import os
import traceback

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("=== Testing WITHOUT Delegates ===")
    
    try:
        print("1. Creating QApplication...")
        app = QApplication(sys.argv)
        print("✅ QApplication created")
        
        print("2. Importing modules...")
        from ga_sc.ui.waypoints_widget import WaypointsWidget
        from ga_sc.SC2.version import SC2Version
        print("✅ Modules imported")
        
        print("3. Creating waypoints widget...")
        widget = WaypointsWidget()
        print("✅ Widget created")
        
        print("4. About to call widget.show()...")
        widget.show()
        print("✅ Widget shown")
        
        print("5. About to call widget.initialize()...")
        widget.initialize()
        print("✅ Widget initialized")
        
        print("6. Creating SC2Version...")
        legacy_version = SC2Version("Legacy of the Void", "3.0.0")
        print("✅ SC2Version created")
        
        print("7. About to set version...")
        widget.set_version(legacy_version)
        print("✅ Version set")
        
        print("8. About to set race...")
        widget.set_race("Protoss")
        print("✅ Race set")
        
        print("9. About to add waypoint...")
        widget._add_waypoint()
        print("✅ Waypoint added")
        
        print("10. About to start event loop...")
        print("=== Testing WITHOUT delegates - if this works, delegates are the issue ===")
        app.exec()
        print("✅ Event loop completed")
        
    except Exception as e:
        print(f"❌ Exception caught: {e}")
        traceback.print_exc()
    
    print("=== Test Completed ===")
    print("Exiting...") 