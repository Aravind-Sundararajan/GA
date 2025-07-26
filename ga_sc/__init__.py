"""
GA_SC - StarCraft 2 Build Order Optimizer

A Python port of SpearOfAdun using PySide6 for the GUI and genetic algorithms
for optimizing StarCraft 2 build orders.
"""

__version__ = "0.1.0"
__author__ = "AspectWaltz"
__email__ = "Aravind.Sundararajan@protonmail.com"

# Only import these when explicitly requested to avoid module import issues


def __getattr__(name):
    if name in ["SpearOfAdunApp", "MainWindow", "ChildWindow"]:
        if name == "SpearOfAdunApp":
            from .application import SpearOfAdunApp
            return SpearOfAdunApp
        elif name == "MainWindow":
            from .main_window import MainWindow
            return MainWindow
        elif name == "ChildWindow":
            from .child_window import ChildWindow
            return ChildWindow
    raise AttributeError(f"module 'ga_sc' has no attribute '{name}'")


__all__ = [
    "SpearOfAdunApp",
    "MainWindow",
    "ChildWindow",
    # Core modules
    "GA",           # Genetic Algorithm module
    "AStar",        # A* Pathfinding module
    "SC2",          # StarCraft 2 data module
    "widgets",      # GUI widgets module
    "base",         # Base utilities module
]
