"""
A* Parent Manager implementations for build order optimization.

This module provides parent relationship management classes for the A* algorithm,
corresponding to ASMultipleParent.h and ASSingleParent.h from the original SCFusion implementation.
"""

from typing import Generic, TypeVar, Optional, List
from dataclasses import dataclass

# Type variables
TNode = TypeVar('TNode')
TTransition = TypeVar('TTransition')
TCost = TypeVar('TCost')


@dataclass
class ParentEntry(Generic[TNode, TTransition, TCost]):
    """
    Entry representing a parent relationship.

    Args:
        parent: The parent node
        transition: The transition that led from parent to child
        cost: The cost to reach the child from this parent
    """
    parent: TNode
    transition: TTransition
    cost: TCost


class ASParentManager(Generic[TNode, TTransition, TCost]):
    """
    Abstract base class for parent relationship management.

    This class provides the interface for managing parent relationships
    in A* search nodes.
    """

    def __init__(self):
        """Initialize the parent manager."""
        self.minimum_cost: Optional[TCost] = None

    def get_cost(self) -> TCost:
        """Get the minimum cost to reach this node."""
        return self.minimum_cost

    def get_last_transition(self) -> Optional[TTransition]:
        """Get the last transition that led to this node."""
        raise NotImplementedError

    def get_parent_node(self) -> Optional[TNode]:
        """Get the parent node."""
        raise NotImplementedError

    def add_parent(self, parent: TNode, cost: TCost, transition: TTransition) -> bool:
        """
        Add a parent relationship.

        Args:
            parent: The parent node
            cost: Cost to reach this node from the parent
            transition: Transition that led from parent to this node

        Returns:
            True if the cost improved, False otherwise
        """
        raise NotImplementedError


class ASMultipleParent(ASParentManager[TNode, TTransition, TCost]):
    """
    Multiple parent manager for A* search.

    This class allows a node to have multiple parents, keeping track of
    the best path to reach the node. Corresponds to CASMultipleParent
    from the original SCFusion implementation.
    """

    def __init__(self):
        """Initialize the multiple parent manager."""
        super().__init__()
        self.parents: List[ParentEntry[TNode, TTransition, TCost]] = []

    def get_last_transition(self) -> Optional[TTransition]:
        """Get the last transition from the best parent."""
        if self.parents:
            # Return transition from the parent with minimum cost
            best_entry = min(self.parents, key=lambda entry: entry.cost)
            return best_entry.transition
        return None

    def get_parent_node(self) -> Optional[TNode]:
        """Get the best parent node."""
        if self.parents:
            # Return parent with minimum cost
            best_entry = min(self.parents, key=lambda entry: entry.cost)
            return best_entry.parent
        return None

    def add_parent(self, parent: TNode, cost: TCost, transition: TTransition) -> bool:
        """
        Add a parent relationship.

        Args:
            parent: The parent node
            cost: Cost to reach this node from the parent
            transition: Transition that led from parent to this node

        Returns:
            True if the cost improved, False otherwise
        """
        # Add the new parent
        entry = ParentEntry(parent, transition, cost)
        self.parents.append(entry)

        # Check if this improves the minimum cost
        if self.minimum_cost is None or cost < self.minimum_cost:
            self.minimum_cost = cost
            return True
        else:
            return False

    def get_all_parents(self) -> List[ParentEntry[TNode, TTransition, TCost]]:
        """
        Get all parent relationships.

        Returns:
            List of all parent entries
        """
        return self.parents.copy()

    def get_best_parent(self) -> Optional[ParentEntry[TNode, TTransition, TCost]]:
        """
        Get the best parent (lowest cost).

        Returns:
            The parent entry with the lowest cost, or None if no parents
        """
        if self.parents:
            return min(self.parents, key=lambda entry: entry.cost)
        return None

    def get_best_parent_tuple(self) -> tuple:
        """
        Get the best parent as a tuple for test compatibility.

        Returns:
            Tuple of (parent, transition, cost) or (None, None, None) if no parents
        """
        if self.parents:
            best_entry = min(self.parents, key=lambda entry: entry.cost)
            return (best_entry.parent, best_entry.transition, best_entry.cost)
        return (None, None, None)


class ASSingleParent(ASParentManager[TNode, TTransition, TCost]):
    """
    Single parent manager for A* search.

    This class allows a node to have only one parent, which is simpler
    but less flexible than multiple parents. Corresponds to ASSingleParent
    from the original SCFusion implementation.
    """

    def __init__(self):
        """Initialize the single parent manager."""
        super().__init__()
        self.parent: Optional[TNode] = None
        self.transition: Optional[TTransition] = None
        self.cost: Optional[TCost] = None  # Add cost attribute for tests

    def get_last_transition(self) -> Optional[TTransition]:
        """Get the transition that led to this node."""
        return self.transition

    def get_parent_node(self) -> Optional[TNode]:
        """Get the parent node."""
        return self.parent

    def add_parent(self, parent: TNode, cost: TCost, transition: TTransition) -> bool:
        """
        Add a parent relationship.

        Args:
            parent: The parent node
            cost: Cost to reach this node from the parent
            transition: Transition that led from parent to this node

        Returns:
            True if this is the first parent or cost improved, False otherwise
        """
        # For single parent, always replace with the new parent
        self.parent = parent
        self.transition = transition
        self.minimum_cost = cost
        self.cost = cost  # Update cost attribute for tests
        return True

    def has_parent(self) -> bool:
        """
        Check if this node has a parent.

        Returns:
            True if the node has a parent, False otherwise
        """
        return self.parent is not None

    def get_best_parent(self) -> Optional[ParentEntry[TNode, TTransition, TCost]]:
        """
        Get the best parent (only parent for single parent manager).

        Returns:
            The parent entry, or None if no parent
        """
        if self.parent is not None:
            return ParentEntry(self.parent, self.transition, self.minimum_cost)
        return None

    def get_best_parent_tuple(self) -> tuple:
        """
        Get the best parent as a tuple for test compatibility.

        Returns:
            Tuple of (parent, transition, cost) or (None, None, None) if no parent
        """
        if self.parent is not None:
            return (self.parent, self.transition, self.minimum_cost)
        return (None, None, None)
