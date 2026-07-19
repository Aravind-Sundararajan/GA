# Debug Scripts

This directory contains debugging and testing scripts that were used during development to isolate and fix issues. These are not part of the formal unit testing framework.

## Script Categories

### Event Loop and Crash Investigation
- `test_alternative_event_loop.py` - Tests alternative event loop approaches
- `test_event_loop.py` - Basic Qt event loop testing
- `test_minimal_crash.py` - Minimal reproduction of crashes
- `test_signal_issue.py` - Signal disconnection/reconnection testing

### Waypoint Widget Debugging (DEPRECATED)
- `test_waypoint_crash_isolate.py` - Isolates waypoint crash causes
- `test_waypoint_debug.py` - Debug wrapper for waypoint testing
- `test_waypoint_fix.py` - Demonstrates crash fixes
- `test_waypoint_fixed.py` - **DEPRECATED** - References removed waypoints_widget_fixed.py
- `test_waypoint_minimal.py` - **DEPRECATED** - References removed waypoints_widget_minimal.py
- `test_waypoint_simple.py` - Simple waypoint operations test
- `test_waypoint_v2.py` - **DEPRECATED** - References removed waypoints_widget_v2.py

### Application Integration Testing
- `test_app.py` - Basic application testing
- `test_core_functionality.py` - Core functionality testing
- `test_full_app_waypoints.py` - Full app waypoints testing
- `test_main_app_waypoints.py` - Main app waypoints testing
- `test_refactored_widgets.py` - **DEPRECATED** - References removed refactored_child_window.py
- `test_waypoints_interaction.py` - Waypoints interaction testing

### Specific Issue Testing
- `test_delegate_crash.py` - Delegate crash investigation
- `test_waypoints_crash.py` - Waypoints crash reproduction
- `test_waypoints_combo.py` - Combo box functionality testing
- `test_waypoints.py` - Basic waypoint management testing

## Deprecated Code Cleanup

The following deprecated files have been removed from the main codebase:

### Removed from `ga_sc/`:
- `AStar/` directory - Empty placeholder code
- `refactored_child_window.py` - Superseded by main child_window.py
- `widgets/waypoints_widget_fixed.py` - Experimental variant
- `widgets/waypoints_widget_minimal.py` - Experimental variant  
- `widgets/waypoints_widget_v2.py` - Experimental variant

### Removed from root:
- `apply_refactored_widgets.py` - No longer needed after refactoring

## Usage

These scripts can be run individually for debugging specific issues:

```bash
# Run a specific debug script
python debug_scripts/test_waypoint_fix.py

# List all available debug scripts
python run_tests.py --list-debug
```

**Note**: Some scripts are marked as DEPRECATED and will exit with an error message, as they reference removed code. These are kept for historical reference only.

## Note

These scripts are for development and debugging purposes only. For formal testing, use the proper unit tests in the `tests/` directory:

```bash
# Run formal unit tests
python run_tests.py --unit

# Run integration tests
python run_tests.py --integration

# Run all formal tests
python run_tests.py --all
``` 