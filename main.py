#!/usr/bin/env python3
"""
Main entry point for SpearOfAdun.
"""

from ga_sc.application import main
import sys
import os

# Add the ga_sc package to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'ga_sc'))


if __name__ == "__main__":
    sys.exit(main())
