#!/usr/bin/env python3
"""
Test script to isolate the delegate crash.
"""

import sys
import traceback
from PySide6.QtWidgets import QApplication, QTableWidget, QTableWidgetItem
from PySide6.QtCore import QTimer


def test_delegate_creation():
    """Test delegate creation without event loop."""
    print("=== Delegate Creation Test ===")

    try:
        print("DEBUG: Importing modules...")
        from ga_sc.widgets.delegates import WaypointUnitsBuildingsDelegate
        print("✓ Imports successful")

        print("DEBUG: Creating delegate...")
        delegate = WaypointUnitsBuildingsDelegate(
            "Wings of Liberty", "Protoss", True)
        print("✓ Delegate created")

        print("DEBUG: Creating another delegate...")
        delegate2 = WaypointUnitsBuildingsDelegate(
            "Wings of Liberty", "Protoss", False)
        print("✓ Second delegate created")

        print("✓ Delegate creation test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def test_delegate_with_table():
    """Test delegate with table widget."""
    print("\n=== Delegate with Table Test ===")

    try:
        print("DEBUG: Importing modules...")
        from ga_sc.widgets.delegates import WaypointUnitsBuildingsDelegate
        print("✓ Imports successful")

        print("DEBUG: Creating QApplication...")
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        print("✓ QApplication ready")

        print("DEBUG: Creating table widget...")
        table = QTableWidget(2, 4)
        table.setHorizontalHeaderLabels(
            ["Time", "Supply", "Units", "Buildings"])
        print("✓ Table widget created")

        print("DEBUG: Creating delegates...")
        units_delegate = WaypointUnitsBuildingsDelegate(
            "Wings of Liberty", "Protoss", True)
        buildings_delegate = WaypointUnitsBuildingsDelegate(
            "Wings of Liberty", "Protoss", False)
        print("✓ Delegates created")

        print("DEBUG: Setting delegates on table...")
        table.setItemDelegateForColumn(2, units_delegate)
        table.setItemDelegateForColumn(3, buildings_delegate)
        print("✓ Delegates set on table")

        print("DEBUG: Adding some data...")
        table.setItem(0, 0, QTableWidgetItem("120.0"))
        table.setItem(0, 1, QTableWidgetItem("50"))
        table.setItem(0, 2, QTableWidgetItem("Zealot (4)"))
        table.setItem(0, 3, QTableWidgetItem("Gateway (2)"))
        print("✓ Data added")

        print("DEBUG: Showing table...")
        table.show()
        print("✓ Table shown")

        print("✓ Delegate with table test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def test_delegate_with_event_loop():
    """Test delegate with event loop."""
    print("\n=== Delegate with Event Loop Test ===")

    try:
        print("DEBUG: Importing modules...")
        from ga_sc.widgets.delegates import WaypointUnitsBuildingsDelegate
        print("✓ Imports successful")

        print("DEBUG: Creating QApplication...")
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        print("✓ QApplication ready")

        print("DEBUG: Creating table widget...")
        table = QTableWidget(2, 4)
        table.setHorizontalHeaderLabels(
            ["Time", "Supply", "Units", "Buildings"])
        print("✓ Table widget created")

        print("DEBUG: Creating delegates...")
        units_delegate = WaypointUnitsBuildingsDelegate(
            "Wings of Liberty", "Protoss", True)
        buildings_delegate = WaypointUnitsBuildingsDelegate(
            "Wings of Liberty", "Protoss", False)
        print("✓ Delegates created")

        print("DEBUG: Setting delegates on table...")
        table.setItemDelegateForColumn(2, units_delegate)
        table.setItemDelegateForColumn(3, buildings_delegate)
        print("✓ Delegates set on table")

        print("DEBUG: Adding some data...")
        table.setItem(0, 0, QTableWidgetItem("120.0"))
        table.setItem(0, 1, QTableWidgetItem("50"))
        table.setItem(0, 2, QTableWidgetItem("Zealot (4)"))
        table.setItem(0, 3, QTableWidgetItem("Gateway (2)"))
        print("✓ Data added")

        print("DEBUG: Showing table...")
        table.show()
        print("✓ Table shown")

        print("DEBUG: Setting up timer...")
        timer = QTimer()
        timer.singleShot(500, app.quit)

        print("DEBUG: Starting event loop...")
        result = app.exec()
        print(f"DEBUG: Event loop finished with result: {result}")

        print("✓ Delegate with event loop test passed")
        return True

    except Exception as e:
        print(f"✗ Exception: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all delegate tests."""
    print("=== Delegate Crash Investigation ===")

    # Test 1: Delegate creation
    if not test_delegate_creation():
        print("✗ Delegate creation test failed")
        return False

    # Test 2: Delegate with table
    if not test_delegate_with_table():
        print("✗ Delegate with table test failed")
        return False

    # Test 3: Delegate with event loop
    if not test_delegate_with_event_loop():
        print("✗ Delegate with event loop test failed")
        return False

    print("\n=== All Delegate Tests Passed! ===")
    print("The delegate itself is not causing the crash.")
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
