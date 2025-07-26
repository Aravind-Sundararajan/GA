#!/usr/bin/env python3
"""
Test script to verify the application runs without warnings.
"""

import sys
import os
import warnings

# Capture warnings to check if they're resolved
warnings.filterwarnings("error")

try:
    # Test importing the application
    from ga_sc.application import SpearOfAdunApp, main

    print("✓ Application imported successfully")

    # Test creating the application (but don't run it)
    app = SpearOfAdunApp()
    print("✓ Application created successfully")

    # Clean up
    app.cleanup()
    print("✓ Application cleaned up successfully")

    print("\nAll tests passed! The warnings should be resolved.")

except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)
