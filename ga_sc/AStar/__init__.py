"""
A* Pathfinding module for build order optimization.

This module provides A* pathfinding algorithms for optimizing build orders
and finding optimal sequences of actions in StarCraft 2.

Features:
- A* search engine for pathfinding
- Multiple parent node support
- Efficient open list management
- Duplicate state detection
- Build order optimization
"""

from .engine import ASEngine
from .state_node import ASBuildStateNode, ASStoreStateNode
from .parent_manager import ASMultipleParent, ASSingleParent
from .open_list_manager import (
    ASVectorOpenListManager,
    ASPriorityQueueOpenListManager,
    ASBinaryTreeOpenListManager
)
from .duplicate_manager import (
    ASHashTableBuildStateDuplicateManager,
    ASHashTableStoreStateDuplicateManager,
    ASNoDuplicateManager
)

__all__ = [
    # Core A* Engine
    "ASEngine",

    # State Nodes
    "ASBuildStateNode",
    "ASStoreStateNode",

    # Parent Management
    "ASMultipleParent",
    "ASSingleParent",

    # Open List Managers
    "ASVectorOpenListManager",
    "ASPriorityQueueOpenListManager",
    "ASBinaryTreeOpenListManager",

    # Duplicate Managers
    "ASHashTableBuildStateDuplicateManager",
    "ASHashTableStoreStateDuplicateManager",
    "ASNoDuplicateManager",
]
