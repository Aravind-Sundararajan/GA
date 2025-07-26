"""
A* Open List Manager implementations for build order optimization.

This module provides open list management classes for the A* algorithm,
corresponding to the various open list manager classes from the original SCFusion implementation.
"""

from typing import Generic, TypeVar, List, Optional
from abc import ABC, abstractmethod
import heapq
import bisect

# Type variables
TNode = TypeVar('TNode')
TCost = TypeVar('TCost')


class ASOpenListManager(ABC, Generic[TNode, TCost]):
    """
    Abstract base class for open list management.

    This class provides the interface for managing the open list of nodes
    to be explored in the A* algorithm.
    """

    @abstractmethod
    def size(self) -> int:
        """Get the number of nodes in the open list."""
        pass

    @abstractmethod
    def pop_front(self) -> TNode:
        """Remove and return the best node from the open list."""
        pass

    @abstractmethod
    def insert(self, node: TNode) -> None:
        """Insert a node into the open list."""
        pass

    @abstractmethod
    def re_sort(self, node: TNode) -> None:
        """Re-sort a node in the open list after its cost changed."""
        pass

    @abstractmethod
    def clear(self) -> None:
        """Clear all nodes from the open list."""
        pass


class ASVectorOpenListManager(ASOpenListManager[TNode, TCost]):
    """
    Vector-based open list manager for A* search.

    This class uses a sorted list to manage the open list, providing
    efficient insertion and removal. Corresponds to CASVectorOpenListManager
    from the original SCFusion implementation.
    """

    def __init__(self):
        """Initialize the vector open list manager."""
        self.open_list: List[TNode] = []

    def size(self) -> int:
        """Get the number of nodes in the open list."""
        return len(self.open_list)

    def pop_front(self) -> TNode:
        """Remove and return the best node from the open list."""
        if not self.open_list:
            raise IndexError("Open list is empty")
        return self.open_list.pop(0)

    def insert(self, node: TNode) -> None:
        """
        Insert a node into the open list in sorted order.

        Uses binary search to find the correct insertion position
        to maintain the list in sorted order by f_cost.
        """
        # Find insertion position using binary search
        left, right = 0, len(self.open_list)

        while left < right:
            mid = (left + right) // 2
            mid_f_cost = self.open_list[mid].get_cost().f_cost
            node_f_cost = node.get_cost().f_cost

            if mid_f_cost < node_f_cost:
                left = mid + 1
            elif mid_f_cost > node_f_cost:
                right = mid
            else:
                # Same f_cost, sort by g_cost (lower g_cost first)
                mid_g_cost = self.open_list[mid].get_cost().g_cost
                node_g_cost = node.get_cost().g_cost
                if mid_g_cost < node_g_cost:
                    left = mid + 1
                else:
                    right = mid

        # Insert at the correct position
        self.open_list.insert(left, node)

    def add_node(self, node: TNode) -> None:
        """Alias for insert method for test compatibility."""
        self.insert(node)

    def get_best_node(self) -> TNode:
        """Alias for pop_front method for test compatibility."""
        return self.pop_front()

    def is_empty(self) -> bool:
        """Check if the open list is empty."""
        return len(self.open_list) == 0

    def re_sort(self, node: TNode) -> None:
        """
        Re-sort a node in the open list after its cost changed.

        Args:
            node: The node to re-sort
        """
        # Remove the node from its current position
        try:
            self.open_list.remove(node)
        except ValueError:
            # Node not found, ignore
            return

        # Re-insert in the correct position
        self.insert(node)

    def clear(self) -> None:
        """Clear all nodes from the open list."""
        self.open_list.clear()


class ASPriorityQueueOpenListManager(ASOpenListManager[TNode, TCost]):
    """
    Priority queue-based open list manager for A* search.

    This class uses a heap-based priority queue for efficient
    insertion and removal of the best node.
    """

    def __init__(self):
        """Initialize the priority queue open list manager."""
        self.open_list: List[TNode] = []
        self.node_set: set = set()  # For O(1) lookup

    def size(self) -> int:
        """Get the number of nodes in the open list."""
        return len(self.open_list)

    def pop_front(self) -> TNode:
        """Remove and return the best node from the open list."""
        if not self.open_list:
            raise IndexError("Open list is empty")

        node = heapq.heappop(self.open_list)
        self.node_set.remove(id(node))
        return node

    def insert(self, node: TNode) -> None:
        """Insert a node into the priority queue."""
        heapq.heappush(self.open_list, node)
        self.node_set.add(id(node))

    def add_node(self, node: TNode) -> None:
        """Alias for insert method for test compatibility."""
        self.insert(node)

    def get_best_node(self) -> TNode:
        """Alias for pop_front method for test compatibility."""
        return self.pop_front()

    def is_empty(self) -> bool:
        """Check if the open list is empty."""
        return len(self.open_list) == 0

    def re_sort(self, node: TNode) -> None:
        """
        Re-sort a node in the open list after its cost changed.

        Note: This is inefficient for priority queues. Consider using
        a different data structure if re-sorting is frequent.

        Args:
            node: The node to re-sort
        """
        # Remove and re-insert (inefficient but functional)
        if id(node) in self.node_set:
            # Create a new list without the node
            new_list = [n for n in self.open_list if id(n) != id(node)]
            self.open_list = new_list
            heapq.heapify(self.open_list)

            # Re-insert the node
            self.insert(node)

    def clear(self) -> None:
        """Clear all nodes from the open list."""
        self.open_list.clear()
        self.node_set.clear()


class ASBinaryTreeOpenListManager(ASOpenListManager[TNode, TCost]):
    """
    Binary tree-based open list manager for A* search.

    This class uses a binary search tree for efficient insertion,
    removal, and re-sorting operations.
    """

    def __init__(self):
        """Initialize the binary tree open list manager."""
        self.open_list: List[TNode] = []

    def size(self) -> int:
        """Get the number of nodes in the open list."""
        return len(self.open_list)

    def pop_front(self) -> TNode:
        """Remove and return the best node from the open list."""
        if not self.open_list:
            raise IndexError("Open list is empty")
        return self.open_list.pop(0)

    def insert(self, node: TNode) -> None:
        """
        Insert a node into the binary tree in sorted order.

        Uses binary search to find the correct insertion position.
        """
        # Find insertion position using binary search
        left, right = 0, len(self.open_list)

        while left < right:
            mid = (left + right) // 2
            mid_f_cost = self.open_list[mid].get_cost().f_cost
            node_f_cost = node.get_cost().f_cost

            if mid_f_cost < node_f_cost:
                left = mid + 1
            elif mid_f_cost > node_f_cost:
                right = mid
            else:
                # Same f_cost, sort by g_cost (lower g_cost first)
                mid_g_cost = self.open_list[mid].get_cost().g_cost
                node_g_cost = node.get_cost().g_cost
                if mid_g_cost < node_g_cost:
                    left = mid + 1
                else:
                    right = mid

        # Insert at the correct position
        self.open_list.insert(left, node)

    def add_node(self, node: TNode) -> None:
        """Alias for insert method for test compatibility."""
        self.insert(node)

    def get_best_node(self) -> TNode:
        """Alias for pop_front method for test compatibility."""
        return self.pop_front()

    def is_empty(self) -> bool:
        """Check if the open list is empty."""
        return len(self.open_list) == 0

    def re_sort(self, node: TNode) -> None:
        """
        Re-sort a node in the open list after its cost changed.

        Args:
            node: The node to re-sort
        """
        # Remove the node from its current position
        try:
            index = self.open_list.index(node)
            self.open_list.pop(index)
        except ValueError:
            # Node not found, ignore
            return

        # Re-insert in the correct position
        self.insert(node)

    def clear(self) -> None:
        """Clear all nodes from the open list."""
        self.open_list.clear()

    def find_node(self, node: TNode) -> Optional[int]:
        """
        Find the index of a node in the open list.

        Args:
            node: The node to find

        Returns:
            Index of the node if found, None otherwise
        """
        try:
            return self.open_list.index(node)
        except ValueError:
            return None
