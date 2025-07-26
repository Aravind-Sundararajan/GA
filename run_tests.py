#!/usr/bin/env python3
"""
Test runner for the SpearOfAdun application.
Runs unit tests and integration tests using the unittest framework.
Supports the new api/ui test structure.
"""

import sys
import os
import unittest
import argparse
from pathlib import Path

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_api_tests():
    """Run all API tests."""
    print("Running API tests...")

    # Discover and run API tests
    loader = unittest.TestLoader()
    start_dir = os.path.join(os.path.dirname(__file__), 'tests', 'api')
    suite = loader.discover(start_dir, pattern='test_*.py')

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


def run_ui_tests():
    """Run all UI tests."""
    print("Running UI tests...")

    # Discover and run UI tests
    loader = unittest.TestLoader()
    start_dir = os.path.join(os.path.dirname(__file__), 'tests', 'ui')
    suite = loader.discover(start_dir, pattern='test_*.py')

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


def run_unit_tests():
    """Run all unit tests (API tests)."""
    return run_api_tests()


def run_integration_tests():
    """Run integration tests (UI tests)."""
    return run_ui_tests()


def run_ga_engine_tests():
    """Run GA engine specific tests."""
    print("Running GA engine tests...")

    # Run GA engine tests specifically
    loader = unittest.TestLoader()
    start_dir = os.path.join(os.path.dirname(__file__), 'tests', 'api')
    suite = loader.discover(start_dir, pattern='test_ga_engine.py')

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


def run_astar_tests():
    """Run A* specific tests."""
    print("Running A* tests...")

    # Run A* tests specifically
    loader = unittest.TestLoader()
    start_dir = os.path.join(os.path.dirname(__file__), 'tests', 'api')
    suite = loader.discover(start_dir, pattern='test_astar*.py')

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


def run_sc2_tests():
    """Run SC2 specific tests."""
    print("Running SC2 tests...")

    # Run SC2 tests specifically
    loader = unittest.TestLoader()
    start_dir = os.path.join(os.path.dirname(__file__), 'tests', 'api')
    suite = loader.discover(start_dir, pattern='test_sc2*.py')

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


def run_all_tests():
    """Run all tests."""
    print("Running all tests...")

    # Run API tests first
    api_success = run_api_tests()

    # Run UI tests
    ui_success = run_ui_tests()

    return api_success and ui_success


def list_debug_scripts():
    """List available debug scripts."""
    debug_dir = os.path.join(os.path.dirname(__file__), 'debug_scripts')
    if os.path.exists(debug_dir):
        print("Available debug scripts:")
        for file in sorted(os.listdir(debug_dir)):
            if file.endswith('.py'):
                print(f"  - {file}")
    else:
        print("No debug scripts found.")


def main():
    """Main test runner function."""
    parser = argparse.ArgumentParser(
        description='Run tests for SpearOfAdun application')
    parser.add_argument('--api', action='store_true',
                        help='Run API tests only')
    parser.add_argument('--ui', action='store_true',
                        help='Run UI tests only')
    parser.add_argument('--unit', action='store_true',
                        help='Run unit tests only (API tests)')
    parser.add_argument('--integration', action='store_true',
                        help='Run integration tests only (UI tests)')
    parser.add_argument('--ga-engine', action='store_true',
                        help='Run GA engine tests only')
    parser.add_argument('--astar', action='store_true',
                        help='Run A* tests only')
    parser.add_argument('--sc2', action='store_true',
                        help='Run SC2 tests only')
    parser.add_argument('--all', action='store_true',
                        help='Run all tests (default)')
    parser.add_argument('--list-debug', action='store_true',
                        help='List available debug scripts')

    args = parser.parse_args()

    if args.list_debug:
        list_debug_scripts()
        return 0

    success = True

    if args.api:
        success = run_api_tests()
    elif args.ui:
        success = run_ui_tests()
    elif args.unit:
        success = run_unit_tests()
    elif args.integration:
        success = run_integration_tests()
    elif args.ga_engine:
        success = run_ga_engine_tests()
    elif args.astar:
        success = run_astar_tests()
    elif args.sc2:
        success = run_sc2_tests()
    else:
        # Default: run all tests
        success = run_all_tests()

    if success:
        print("\n✅ All tests passed!")
        return 0
    else:
        print("\n❌ Some tests failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
