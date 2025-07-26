"""
Integration test for A* pathfinding algorithm.

This test demonstrates the A* algorithm working with a simple pathfinding problem.
"""

from ga_sc.AStar.engine import ASEngine
from ga_sc.AStar.state_node import ASStateNode
from ga_sc.AStar.parent_manager import ASMultipleParent
from ga_sc.AStar.open_list_manager import ASVectorOpenListManager
from ga_sc.AStar.duplicate_manager import ASNoDuplicateManager
import unittest
import sys
import os
from typing import List, Optional
from dataclasses import dataclass

# Add the parent directory to the path to import the modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


@dataclass
class SimpleConfig:
    """Simple configuration for testing."""
    max_iterations: int = 1000
    debug_output: bool = False


@dataclass
class SimpleState:
    """Simple state representing a position in a grid."""
    x: int
    y: int
    target_x: int = 5
    target_y: int = 5

    def calculate_expected_cost(self, config: SimpleConfig) -> float:
        """Calculate Manhattan distance to target."""
        return abs(self.x - self.target_x) + abs(self.y - self.target_y)

    def is_completed(self, config: SimpleConfig) -> bool:
        """Check if we've reached the target."""
        return self.x == self.target_x and self.y == self.target_y

    def get_transitions(self, config: SimpleConfig) -> List['SimpleTransition']:
        """Get possible moves (up, down, left, right)."""
        moves = []
        if self.x < self.target_x:
            moves.append(SimpleTransition("right", 1.0))
        if self.x > self.target_x:
            moves.append(SimpleTransition("left", 1.0))
        if self.y < self.target_y:
            moves.append(SimpleTransition("down", 1.0))
        if self.y > self.target_y:
            moves.append(SimpleTransition("up", 1.0))
        return moves

    def copy(self) -> 'SimpleState':
        """Create a copy of this state."""
        return SimpleState(self.x, self.y, self.target_x, self.target_y)

    def apply_transition(self, config: SimpleConfig, parent_cost, transition: 'SimpleTransition') -> 'SimpleCost':
        """Apply a transition and return the new cost."""
        if hasattr(parent_cost, 'g_cost'):
            g_cost = parent_cost.g_cost
        else:
            g_cost = float(parent_cost)

        if transition.direction == "right":
            self.x += 1
        elif transition.direction == "left":
            self.x -= 1
        elif transition.direction == "down":
            self.y += 1
        elif transition.direction == "up":
            self.y -= 1

        return SimpleCost(g_cost + transition.cost, self.calculate_expected_cost(config))

    def __hash__(self):
        return hash((self.x, self.y))

    def __eq__(self, other):
        if not isinstance(other, SimpleState):
            return False
        return self.x == other.x and self.y == other.y


@dataclass
class SimpleTransition:
    """Simple transition representing a move."""
    direction: str
    cost: float


@dataclass
class SimpleCost:
    """Simple cost structure."""
    g_cost: float
    h_cost: float

    @property
    def f_cost(self) -> float:
        return self.g_cost + self.h_cost

    def __add__(self, other):
        if isinstance(other, SimpleCost):
            return SimpleCost(self.g_cost + other.g_cost, self.h_cost + other.h_cost)
        return SimpleCost(self.g_cost + other, self.h_cost)

    def __lt__(self, other):
        if isinstance(other, SimpleCost):
            return self.f_cost < other.f_cost
        return self.f_cost < other

    def __le__(self, other):
        if isinstance(other, SimpleCost):
            return self.f_cost <= other.f_cost
        return self.f_cost <= other


class SimpleStateNode(ASStateNode[SimpleConfig, SimpleState, SimpleTransition, SimpleCost, 'SimpleStateNode']):
    """Simple state node for testing."""

    def __init__(self, state: SimpleState, expected_cost, parent: Optional['SimpleStateNode'] = None):
        # Handle both SimpleCost and float expected_cost
        if isinstance(expected_cost, SimpleCost):
            cost_obj = expected_cost
        else:
            cost_obj = SimpleCost(0.0, float(expected_cost))

        super().__init__(state, cost_obj)
        self._parent_manager = ASMultipleParent()
        self._parent = parent
        self._state = state
        self._cost = cost_obj

    def get_parent(self) -> 'SimpleStateNode':
        return self._parent

    def get_cost(self) -> SimpleCost:
        return self._cost

    def get_state(self, config: SimpleConfig, initial_states: List[SimpleState]) -> SimpleState:
        return self._state

    def add_parent(self, parent_node: 'SimpleStateNode', cost: SimpleCost, transition: SimpleTransition) -> bool:
        """Add a parent relationship and update the cost."""
        # Update the cost when adding a parent
        self._cost = cost
        return self._parent_manager.add_parent(parent_node, cost, transition)


class TestAStarIntegration(unittest.TestCase):
    """Integration test for A* algorithm."""

    def setUp(self):
        """Set up test fixtures."""
        self.config = SimpleConfig()
        self.duplicate_manager = ASNoDuplicateManager()
        self.open_list_manager = ASVectorOpenListManager()
        self.engine = ASEngine(
            self.config,
            SimpleStateNode,
            ASMultipleParent,
            self.duplicate_manager,
            self.open_list_manager
        )

    def test_simple_pathfinding(self):
        """Test simple pathfinding from (0,0) to (5,5)."""
        # Start at (0,0), target at (5,5)
        initial_state = SimpleState(0, 0, 5, 5)
        self.engine.add_initial_state(initial_state)
        self.engine.reset()

        # Re-add initial state after reset (reset clears the open list)
        self.engine.add_initial_state(initial_state)

        # Run the A* algorithm
        result = self.engine.run()

        # Verify we found a solution
        self.assertIsNotNone(result)
        final_state = result.get_state(self.config, [])
        self.assertEqual(final_state.x, 5)
        self.assertEqual(final_state.y, 5)

        # Verify the path cost is reasonable (should be 10 for Manhattan distance)
        final_cost = result.get_cost()
        self.assertGreaterEqual(final_cost.g_cost, 10.0)
        self.assertLessEqual(final_cost.g_cost, 12.0)  # Allow some tolerance

    def test_short_pathfinding(self):
        """Test pathfinding for a shorter path."""
        # Start at (0,0), target at (2,2)
        initial_state = SimpleState(0, 0, 2, 2)
        self.engine.add_initial_state(initial_state)
        self.engine.reset()

        # Re-add initial state after reset (reset clears the open list)
        self.engine.add_initial_state(initial_state)

        # Run the A* algorithm
        result = self.engine.run()

        # Verify we found a solution
        self.assertIsNotNone(result)
        final_state = result.get_state(self.config, [])
        self.assertEqual(final_state.x, 2)
        self.assertEqual(final_state.y, 2)

        # Verify the path cost is reasonable (should be 4 for Manhattan distance)
        final_cost = result.get_cost()
        self.assertGreaterEqual(final_cost.g_cost, 4.0)
        self.assertLessEqual(final_cost.g_cost, 6.0)  # Allow some tolerance

    def test_already_at_target(self):
        """Test when already at the target."""
        # Start at (5,5), target at (5,5)
        initial_state = SimpleState(5, 5, 5, 5)
        self.engine.add_initial_state(initial_state)
        self.engine.reset()

        # Re-add initial state after reset (reset clears the open list)
        self.engine.add_initial_state(initial_state)

        # Run the A* algorithm
        result = self.engine.run()

        # Verify we found a solution immediately
        self.assertIsNotNone(result)
        final_state = result.get_state(self.config, [])
        self.assertEqual(final_state.x, 5)
        self.assertEqual(final_state.y, 5)

        # Verify the path cost is 0
        final_cost = result.get_cost()
        self.assertEqual(final_cost.g_cost, 0.0)


if __name__ == '__main__':
    unittest.main()
