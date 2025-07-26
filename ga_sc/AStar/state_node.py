"""
A* State Node implementations for build order optimization.

This module provides state node classes for the A* algorithm,
corresponding to ASBuildStateNode.h and ASStoreStateNode.h from the original SCFusion implementation.
"""

from typing import Generic, TypeVar, Optional, List
from abc import ABC, abstractmethod

# Type variables
TConfig = TypeVar('TConfig')
TState = TypeVar('TState')
TTransition = TypeVar('TTransition')
TCost = TypeVar('TCost')
TParent = TypeVar('TParent')


class ASStateNode(ABC, Generic[TConfig, TState, TTransition, TCost, TParent]):
    """
    Abstract base class for A* state nodes.

    This class provides the interface for state nodes in the A* algorithm.
    """

    def __init__(self, state: TState, expected_cost: TCost):
        """
        Initialize a state node.

        Args:
            state: The state represented by this node
            expected_cost: The expected cost to reach the goal from this state
        """
        self.expected_cost = expected_cost

    @abstractmethod
    def get_parent(self) -> TParent:
        """Get the parent relationship manager."""
        pass

    @abstractmethod
    def get_cost(self) -> TCost:
        """Get the actual cost to reach this node."""
        pass

    def get_expected_cost(self) -> TCost:
        """Get the expected cost to reach the goal from this state."""
        return self.expected_cost

    @abstractmethod
    def get_state(self, config: TConfig, initial_states: List[TState]) -> TState:
        """
        Get the state represented by this node.

        Args:
            config: Configuration for the search
            initial_states: List of initial states

        Returns:
            The state represented by this node
        """
        pass

    @abstractmethod
    def add_parent(self, parent_node: 'ASStateNode', cost: TCost, transition: TTransition) -> bool:
        """
        Add a parent relationship to this node.

        Args:
            parent_node: The parent node
            cost: Cost to reach this node from the parent
            transition: Transition that led from parent to this node

        Returns:
            True if the cost improved, False otherwise
        """
        pass

    def get_total_cost(self) -> TCost:
        """Get the total cost (actual + expected) for this node."""
        return self.get_cost() + self.expected_cost

    def __lt__(self, other: 'ASStateNode') -> bool:
        """Compare nodes by total cost for priority queue ordering."""
        return self.get_total_cost() < other.get_total_cost()


class ASBuildStateNode(ASStateNode[TConfig, TState, TTransition, TCost, TParent]):
    """
    Build state node for A* search.

    This class represents a state in the build order optimization search,
    corresponding to CASBuildStateNode from the original SCFusion implementation.
    """

    def __init__(self, state: TState, expected_cost: TCost, parent_class: type):
        """
        Initialize a build state node.

        Args:
            state: The state represented by this node
            expected_cost: The expected cost to reach the goal
            parent_class: Class for managing parent relationships
        """
        super().__init__(state, expected_cost)
        self.parent = parent_class()

    def get_parent(self) -> TParent:
        """Get the parent relationship manager."""
        return self.parent

    def get_cost(self) -> TCost:
        """Get the actual cost to reach this node."""
        return self.parent.get_cost()

    def get_state(self, config: TConfig, initial_states: List[TState]) -> TState:
        """
        Get the state represented by this node.

        This method reconstructs the state by following the parent chain
        and applying transitions backwards from the initial state.

        Args:
            config: Configuration for the search
            initial_states: List of initial states

        Returns:
            The state represented by this node
        """
        if not self.parent.get_last_transition():
            # Root node, return initial state
            state = initial_states[0].copy() if initial_states else None
            if state:
                state.init(config)
            return state
        else:
            # Get parent state and apply transition
            parent_node = self.parent.get_parent_node()
            if parent_node:
                state = parent_node.get_state(config, initial_states)
                state.apply_transition(
                    config, parent_node.get_cost(), self.parent.get_last_transition())
                return state
            else:
                # Fallback to initial state
                state = initial_states[0].copy() if initial_states else None
                if state:
                    state.init(config)
                return state

    def add_parent(self, parent_node: 'ASBuildStateNode', cost: TCost, transition: TTransition) -> bool:
        """
        Add a parent relationship to this node.

        Args:
            parent_node: The parent node
            cost: Cost to reach this node from the parent
            transition: Transition that led from parent to this node

        Returns:
            True if the cost improved, False otherwise
        """
        return self.parent.add_parent(parent_node, cost, transition)


class ASStoreStateNode(ASStateNode[TConfig, TState, TTransition, TCost, TParent]):
    """
    Store state node for A* search.

    This class stores the complete state directly rather than reconstructing it,
    corresponding to CASStoreStateNode from the original SCFusion implementation.
    """

    def __init__(self, state: TState, expected_cost: TCost, parent_class: type):
        """
        Initialize a store state node.

        Args:
            state: The state to store
            expected_cost: The expected cost to reach the goal
            parent_class: Class for managing parent relationships
        """
        super().__init__(state, expected_cost)
        self.stored_state = state
        self.parent = parent_class()

    def get_parent(self) -> TParent:
        """Get the parent relationship manager."""
        return self.parent

    def get_cost(self) -> TCost:
        """Get the actual cost to reach this node."""
        return self.parent.get_cost()

    def get_state(self, config: TConfig, initial_states: List[TState]) -> TState:
        """
        Get the stored state.

        Args:
            config: Configuration for the search (unused for stored state)
            initial_states: List of initial states (unused for stored state)

        Returns:
            The stored state
        """
        return self.stored_state.copy()

    def add_parent(self, parent_node: 'ASStoreStateNode', cost: TCost, transition: TTransition) -> bool:
        """
        Add a parent relationship to this node.

        Args:
            parent_node: The parent node
            cost: Cost to reach this node from the parent
            transition: Transition that led from parent to this node

        Returns:
            True if the cost improved, False otherwise
        """
        return self.parent.add_parent(parent_node, cost, transition)
