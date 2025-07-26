#!/usr/bin/env python3
"""
Simple test script to check if _add_initial_units method is working.
"""

from ga_sc.SC2.state import SC2State
from ga_sc.SC2.enums import SC2Race
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Clear any cached modules
if 'ga_sc.SC2.state' in sys.modules:
    del sys.modules['ga_sc.SC2.state']


def create_mock_race_data():
    """Create a simple mock race data."""
    return type('RaceData', (), {
        'buildings': [],
        'units': [],
        'research': []
    })()


def test_method():
    """Test the _set_initial_minerals method."""
    print("Testing _set_initial_minerals method...")

    # Create state
    race_data = create_mock_race_data()
    state = SC2State(SC2Race.PROTOSS, race_data)

    print(f"Initial minerals: {state.minerals}")

    # Call the method directly
    try:
        state._set_initial_minerals()
        print(f"After _set_initial_minerals - minerals: {state.minerals}")

        if state.minerals == 50.0:
            print("✅ Method is working (minerals set to 50.0)")
        else:
            print(
                f"❌ Method is not working (unexpected value: {state.minerals})")

    except Exception as e:
        print(f"❌ Exception: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_method()
