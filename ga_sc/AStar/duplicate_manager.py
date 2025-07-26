"""
A* Duplicate Manager implementations for build order optimization.

This module provides duplicate state detection classes for the A* algorithm,
corresponding to the various duplicate manager classes from the original SCFusion implementation.
"""

from typing import Generic, TypeVar, Optional, Dict, Any, List
from abc import ABC, abstractmethod

# Type variables
TNode = TypeVar('TNode')
TState = TypeVar('TState')


class ASDuplicateManager(ABC, Generic[TNode, TState]):
    """
    Abstract base class for duplicate state detection.

    This class provides the interface for detecting and managing
    duplicate states in the A* algorithm.
    """

    @abstractmethod
    def get_duplicate(self, state: TState) -> Optional[TNode]:
        """
        Check if a state already exists and return the corresponding node.

        Args:
            state: The state to check for duplicates

        Returns:
            The existing node if found, None otherwise
        """
        pass

    @abstractmethod
    def insert(self, state: TState, node: TNode) -> None:
        """
        Insert a state-node pair into the duplicate manager.

        Args:
            state: The state to store
            node: The node associated with the state
        """
        pass

    @abstractmethod
    def clear(self) -> None:
        """Clear all stored state-node pairs."""
        pass


class ASHashTableBuildStateDuplicateManager(ASDuplicateManager[TNode, TState]):
    """
    Hash table-based duplicate manager for build states.

    This class uses a hash table to efficiently detect duplicate
    build states. Corresponds to CASHashTableBuildStateDuplicateManager
    from the original SCFusion implementation.
    """

    def __init__(self):
        """Initialize the hash table duplicate manager."""
        self.hash_table: Dict[int, TNode] = {}

    def get_duplicate(self, state: TState) -> Optional[TNode]:
        """
        Check if a build state already exists.

        Args:
            state: The build state to check for duplicates

        Returns:
            The existing node if found, None otherwise
        """
        state_hash = self._hash_build_state(state)
        return self.hash_table.get(state_hash)

    def insert(self, state: TState, node: TNode) -> None:
        """
        Insert a build state-node pair.

        Args:
            state: The build state to store
            node: The node associated with the state
        """
        state_hash = self._hash_build_state(state)
        self.hash_table[state_hash] = node

    def clear(self) -> None:
        """Clear all stored state-node pairs."""
        self.hash_table.clear()

    def add_visited_state(self, node: TNode) -> None:
        """Alias for insert method for test compatibility."""
        self.insert(node.state, node)

    def is_duplicate(self, node: TNode) -> bool:
        """Alias for get_duplicate method for test compatibility."""
        return self.get_duplicate(node.state) is not None

    def visited_states(self) -> List[TNode]:
        """Get list of visited states for test compatibility."""
        return list(self.hash_table.values())

    def _hash_build_state(self, state: TState) -> int:
        """
        Generate a hash for a build state.

        Args:
            state: The build state to hash

        Returns:
            Hash value for the state
        """
        # This is a placeholder implementation
        # In practice, this should use a proper hash function
        # that considers the relevant aspects of the build state
        return hash(str(state))


class ASHashTableStoreStateDuplicateManager(ASDuplicateManager[TNode, TState]):
    """
    Hash table-based duplicate manager for stored states.

    This class uses a hash table to efficiently detect duplicate
    stored states. Corresponds to CASHashTableStoreStateDuplicateManager
    from the original SCFusion implementation.
    """

    def __init__(self):
        """Initialize the hash table duplicate manager."""
        self.hash_table: Dict[int, TNode] = {}

    def get_duplicate(self, state: TState) -> Optional[TNode]:
        """
        Check if a stored state already exists.

        Args:
            state: The stored state to check for duplicates

        Returns:
            The existing node if found, None otherwise
        """
        state_hash = self._hash_stored_state(state)
        return self.hash_table.get(state_hash)

    def insert(self, state: TState, node: TNode) -> None:
        """
        Insert a stored state-node pair.

        Args:
            state: The stored state to store
            node: The node associated with the state
        """
        state_hash = self._hash_stored_state(state)
        self.hash_table[state_hash] = node

    def clear(self) -> None:
        """Clear all stored state-node pairs."""
        self.hash_table.clear()

    def add_visited_state(self, node: TNode) -> None:
        """Alias for insert method for test compatibility."""
        self.insert(node.state, node)

    def is_duplicate(self, node: TNode) -> bool:
        """Alias for get_duplicate method for test compatibility."""
        return self.get_duplicate(node.state) is not None

    def visited_states(self) -> List[TNode]:
        """Get list of visited states for test compatibility."""
        return list(self.hash_table.values())

    def _hash_stored_state(self, state: TState) -> int:
        """
        Generate a hash for a stored state.

        Args:
            state: The stored state to hash

        Returns:
            Hash value for the state
        """
        # This is a placeholder implementation
        # In practice, this should use a proper hash function
        # that considers the relevant aspects of the stored state
        return hash(str(state))


class ASNoDuplicateManager(ASDuplicateManager[TNode, TState]):
    """
    No duplicate detection manager.

    This class provides no duplicate detection, allowing all states
    to be treated as unique. Corresponds to CASNoDuplicateManager
    from the original SCFusion implementation.
    """

    def __init__(self):
        """Initialize the no duplicate manager."""
        self.stored_nodes: List[TNode] = []  # For test compatibility

    def get_duplicate(self, state: TState) -> Optional[TNode]:
        """
        Always return None (no duplicate detection).

        Args:
            state: The state to check (ignored)

        Returns:
            Always None
        """
        return None

    def insert(self, state: TState, node: TNode) -> None:
        """
        Insert a state-node pair.

        Args:
            state: The state to store
            node: The node associated with the state
        """
        # Store for test compatibility
        self.stored_nodes.append(node)

    def clear(self) -> None:
        """Clear all stored state-node pairs."""
        self.stored_nodes.clear()

    def add_visited_state(self, node: TNode) -> None:
        """Alias for insert method for test compatibility."""
        self.insert(node.state, node)

    def is_duplicate(self, node: TNode) -> bool:
        """Alias for get_duplicate method for test compatibility."""
        return self.get_duplicate(node.state) is not None

    def visited_states(self) -> List[TNode]:
        """Get list of visited states for test compatibility."""
        return self.stored_nodes


class ASAdvancedDuplicateManager(ASDuplicateManager[TNode, TState]):
    """
    Advanced duplicate manager with multiple detection strategies.

    This class provides more sophisticated duplicate detection
    with configurable strategies.
    """

    def __init__(self, use_hash_table: bool = True, use_equality_check: bool = True):
        """
        Initialize the advanced duplicate manager.

        Args:
            use_hash_table: Whether to use hash table for fast lookup
            use_equality_check: Whether to use equality check for verification
        """
        self.use_hash_table = use_hash_table
        self.use_equality_check = use_equality_check

        if use_hash_table:
            self.hash_table: Dict[int, TNode] = {}
        else:
            self.hash_table = None

        if use_equality_check:
            self.state_list: list = []
        else:
            self.state_list = None

    def get_duplicate(self, state: TState) -> Optional[TNode]:
        """
        Check for duplicates using configured strategies.

        Args:
            state: The state to check for duplicates

        Returns:
            The existing node if found, None otherwise
        """
        # Hash table lookup (fast)
        if self.use_hash_table and self.hash_table is not None:
            state_hash = hash(str(state))
            candidate = self.hash_table.get(state_hash)

            if candidate is not None:
                # Verify with equality check if enabled
                if self.use_equality_check:
                    candidate_state = candidate.get_state(None, [])
                    if state == candidate_state:
                        return candidate
                else:
                    return candidate

        # Equality check (slower but more accurate)
        if self.use_equality_check and self.state_list is not None:
            for stored_node in self.state_list:
                stored_state = stored_node.get_state(None, [])
                if state == stored_state:
                    return stored_node

        return None

    def insert(self, state: TState, node: TNode) -> None:
        """
        Insert a state-node pair using configured strategies.

        Args:
            state: The state to store
            node: The node associated with the state
        """
        # Store in hash table
        if self.use_hash_table and self.hash_table is not None:
            state_hash = hash(str(state))
            self.hash_table[state_hash] = node

        # Store in state list
        if self.use_equality_check and self.state_list is not None:
            self.state_list.append(node)

    def clear(self) -> None:
        """Clear all stored state-node pairs."""
        if self.hash_table is not None:
            self.hash_table.clear()
        if self.state_list is not None:
            self.state_list.clear()
