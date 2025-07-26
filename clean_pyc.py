#!/usr/bin/env python3
"""
Utility script to clean Python cache files (.pyc and __pycache__).
Run this script whenever you encounter module import issues.
"""

import os
import sys
import shutil
from pathlib import Path


def clean_pyc_files(directory="."):
    """Remove all .pyc files and __pycache__ directories."""
    directory = Path(directory).resolve()

    print(f"Cleaning Python cache files in: {directory}")

    # Remove .pyc files
    pyc_count = 0
    for pyc_file in directory.rglob("*.pyc"):
        try:
            pyc_file.unlink()
            pyc_count += 1
            print(f"  Removed: {pyc_file}")
        except Exception as e:
            print(f"  Error removing {pyc_file}: {e}")

    # Remove __pycache__ directories
    cache_count = 0
    for cache_dir in directory.rglob("__pycache__"):
        try:
            shutil.rmtree(cache_dir)
            cache_count += 1
            print(f"  Removed: {cache_dir}")
        except Exception as e:
            print(f"  Error removing {cache_dir}: {e}")

    print(f"\nCleanup complete:")
    print(f"  - Removed {pyc_count} .pyc files")
    print(f"  - Removed {cache_count} __pycache__ directories")


if __name__ == "__main__":
    # Clean current directory by default
    clean_pyc_files()
