"""
Unit tests for A* pathfinding module components.
"""

from ga_sc.AStar.duplicate_manager import (
    ASHashTableBuildStateDuplicateManager,
    ASHashTableStoreStateDuplicateManager,
    ASNoDuplicateManager,
    ASDuplicateManager
)
from ga_sc.AStar.open_list_manager import (
    ASVectorOpenListManager,
    ASPriorityQueueOpenListManager,
    ASBinaryTreeOpenListManager,
    ASOpenListManager
)
from ga_sc.AStar.parent_manager import ASMultipleParent, ASSingleParent, ASParentManager, ParentEntry
from ga_sc.AStar.state_node import ASBuildStateNode, ASStoreStateNode, ASStateNode
from ga_sc.AStar.engine import ASEngine
import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
import os
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

# Add the parent directory to the path to import the modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


# Test data structures for A* testing
@dataclass
class TestConfig:
    """Test configuration for A* testing."""
    max_iterations: int = 1000
    debug_output: bool = False


@dataclass
class TestState:
    """Test state for A* testing."""
    value: int
    description: str = ""


@dataclass
class TestTransition:
    """Test transition for A* testing."""
    action: str
    cost: float

    def __lt__(self, other: 'TestTransition') -> bool:
        """Compare transitions by cost for sorting."""
        return self.cost < other.cost


@dataclass
class TestCost:
    """Test cost for A* testing."""
    g_cost: float
    h_cost: float

    @property
    def f_cost(self) -> float:
        return self.g_cost + self.h_cost

    def __lt__(self, other: 'TestCost') -> bool:
        """Compare costs by f_cost for sorting."""
        return self.f_cost < other.f_cost

    def __add__(self, other: 'TestCost') -> 'TestCost':
        """Add two costs together."""
        return TestCost(self.g_cost + other.g_cost, self.h_cost + other.h_cost)


class MockASStateNode(ASStateNode[TestConfig, TestState, TestTransition, TestCost, 'MockASStateNode']):
    """Test implementation of ASStateNode."""

    def __init__(self, state: TestState, g_cost: float, h_cost: float, parent: Optional['MockASStateNode'] = None):
        # Create a TestCost object for the expected_cost (heuristic)
        # expected_cost should be heuristic only
        expected_cost = TestCost(0.0, h_cost)
        super().__init__(state, expected_cost)
        self.state = state  # Add state attribute for tests
        self.cost = TestCost(g_cost, h_cost)  # Add cost attribute for tests
        self._parent_manager = ASMultipleParent()
        self.parent = parent  # Add parent attribute for tests

    def get_transitions(self, config: TestConfig) -> List[TestTransition]:
        """Get possible transitions from this state."""
        if self.state.value < 10:
            return [
                TestTransition("increment", 1.0),
                TestTransition("double", 2.0)
            ]
        return []

    def apply_transition(self, transition: TestTransition) -> 'MockASStateNode':
        """Apply a transition to create a new state."""
        if transition.action == "increment":
            new_state = TestState(self.state.value + 1,
                                  f"incremented {self.state.value}")
            return MockASStateNode(new_state, self.cost.g_cost + transition.cost, self.cost.h_cost, self)
        elif transition.action == "double":
            new_state = TestState(self.state.value * 2,
                                  f"doubled {self.state.value}")
            return MockASStateNode(new_state, self.cost.g_cost + transition.cost, self.cost.h_cost, self)
        return self

    def is_goal(self, config: TestConfig) -> bool:
        """Check if this state is a goal state."""
        return self.state.value >= 10

    def get_heuristic_cost(self, config: TestConfig) -> float:
        """Get heuristic cost to goal."""
        return max(0, 10 - self.state.value)

    def get_parent(self):
        """Get the parent relationship manager."""
        return self._parent_manager

    def get_cost(self) -> TestCost:
        """Get the actual cost to reach this node."""
        return self.cost

    def get_state(self, config: TestConfig, initial_states: List[TestState]) -> TestState:
        """Get the state represented by this node."""
        return self.state

    def add_parent(self, parent_node: 'MockASStateNode', cost: TestCost, transition: TestTransition) -> bool:
        """Add a parent relationship to this node."""
        return self._parent_manager.add_parent(parent_node, cost, transition)


class TestASEngine(unittest.TestCase):
    """Test cases for ASEngine class."""

    def setUp(self):
        """Set up test fixtures."""
        self.config = TestConfig(max_iterations=100, debug_output=False)
        self.duplicate_manager = ASNoDuplicateManager[MockASStateNode, TestState](
        )
        self.open_list_manager = ASVectorOpenListManager[MockASStateNode, TestCost](
        )
        self.initial_state = TestState(1, "initial")
        self.initial_node = MockASStateNode(self.initial_state, 0.0, 9.0)

        self.engine = ASEngine(
            config=self.config,
            node_class=MockASStateNode,
            parent_class=ASMultipleParent,
            duplicate_manager=self.duplicate_manager,
            open_list_manager=self.open_list_manager
        )

    def test_initialization(self):
        """Test ASEngine initialization."""
        self.assertIsNotNone(self.engine)
        self.assertEqual(self.engine.config, self.config)
        self.assertEqual(self.engine.node_class, MockASStateNode)
        self.assertEqual(self.engine.parent_class, ASMultipleParent)
        self.assertEqual(self.engine.duplicate_manager, self.duplicate_manager)
        self.assertEqual(self.engine.open_list_manager, self.open_list_manager)
        self.assertIsNone(self.engine.final_node)
        self.assertEqual(self.engine.iteration_count, 0)
        self.assertFalse(self.engine.stop_flag)

    def test_add_initial_state(self):
        """Test adding initial state."""
        self.engine.add_initial_state(self.initial_state)
        self.assertEqual(len(self.engine.open_list_manager.open_list), 1)
        # Check that a node was added (don't compare specific instances)
        self.assertIsInstance(
            self.engine.open_list_manager.open_list[0], MockASStateNode)

    def test_reset(self):
        """Test engine reset."""
        self.engine.add_initial_state(self.initial_state)
        self.engine.iteration_count = 50
        self.engine.final_node = self.initial_node
        self.engine.stop_flag = True

        self.engine.reset()

        self.assertIsNone(self.engine.final_node)
        self.assertEqual(self.engine.iteration_count, 0)
        self.assertFalse(self.engine.stop_flag)
        # After reset, the open list should be empty (reset clears it)
        self.assertEqual(len(self.engine.open_list_manager.open_list), 0)

    def test_stop_search(self):
        """Test stopping search."""
        self.engine.stop_search()
        self.assertTrue(self.engine.stop_flag)

    def test_get_final_node(self):
        """Test getting final node."""
        self.engine.final_node = self.initial_node
        result = self.engine.get_final_node()
        self.assertEqual(result, self.initial_node)

    def test_set_debug_output(self):
        """Test setting debug output."""
        self.engine.set_debug_output(True)
        self.assertTrue(self.engine.config.debug_output)

    def test_run_simple_path(self):
        """Test running A* on a simple path."""
        self.engine.add_initial_state(self.initial_state)
        result = self.engine.run()

        self.assertIsNotNone(result)
        self.assertTrue(result.is_goal(self.config))
        # Any value >= 10 is a valid goal
        self.assertGreaterEqual(result.state.value, 10)

    def test_run_with_stop(self):
        """Test running A* with stop condition."""
        self.engine.add_initial_state(self.initial_node)
        self.engine.stop_search()
        result = self.engine.run()

        self.assertIsNone(result)


class TestASStateNode(unittest.TestCase):
    """Test cases for ASStateNode classes."""

    def setUp(self):
        """Set up test fixtures."""
        self.config = TestConfig()
        self.state = TestState(5, "test")
        self.cost = TestCost(2.0, 3.0)
        self.parent_node = MockASStateNode(TestState(4, "parent"), 1.0, 4.0)

    def test_as_state_node_initialization(self):
        """Test ASStateNode initialization."""
        node = MockASStateNode(self.state, self.cost.g_cost,
                               self.cost.h_cost, self.parent_node)

        self.assertEqual(node.state, self.state)
        self.assertEqual(node.cost.g_cost, self.cost.g_cost)
        self.assertEqual(node.cost.h_cost, self.cost.h_cost)
        self.assertEqual(node.parent, self.parent_node)

    def test_get_transitions(self):
        """Test getting transitions from state."""
        node = MockASStateNode(self.state, self.cost.g_cost, self.cost.h_cost)
        transitions = node.get_transitions(self.config)

        self.assertEqual(len(transitions), 2)
        self.assertEqual(transitions[0].action, "increment")
        self.assertEqual(transitions[1].action, "double")

    def test_apply_transition_increment(self):
        """Test applying increment transition."""
        node = MockASStateNode(self.state, self.cost.g_cost, self.cost.h_cost)
        transition = TestTransition("increment", 1.0)
        new_node = node.apply_transition(transition)

        self.assertEqual(new_node.state.value, 6)
        self.assertEqual(new_node.cost.g_cost, 3.0)
        self.assertEqual(new_node.parent, node)

    def test_apply_transition_double(self):
        """Test applying double transition."""
        node = MockASStateNode(self.state, self.cost.g_cost, self.cost.h_cost)
        transition = TestTransition("double", 2.0)
        new_node = node.apply_transition(transition)

        self.assertEqual(new_node.state.value, 10)
        self.assertEqual(new_node.cost.g_cost, 4.0)
        self.assertEqual(new_node.parent, node)

    def test_is_goal(self):
        """Test goal state detection."""
        node_below = MockASStateNode(TestState(5, "below"), 0.0, 0.0)
        node_goal = MockASStateNode(TestState(10, "goal"), 0.0, 0.0)

        self.assertFalse(node_below.is_goal(self.config))
        self.assertTrue(node_goal.is_goal(self.config))

    def test_get_heuristic_cost(self):
        """Test heuristic cost calculation."""
        node = MockASStateNode(self.state, 0.0, 0.0)
        h_cost = node.get_heuristic_cost(self.config)

        self.assertEqual(h_cost, 5.0)  # 10 - 5 = 5


class TestASBuildStateNode(unittest.TestCase):
    """Test cases for ASBuildStateNode class."""

    def setUp(self):
        """Set up test fixtures."""
        self.config = TestConfig()
        self.state = TestState(5, "test")
        self.cost = TestCost(2.0, 3.0)

    def test_build_state_node_initialization(self):
        """Test ASBuildStateNode initialization."""
        node = ASBuildStateNode(self.state, self.cost, ASMultipleParent)

        # Test that the node was created successfully
        self.assertIsNotNone(node)
        self.assertIsNotNone(node.parent)

    def test_build_state_node_with_parent(self):
        """Test ASBuildStateNode with parent."""
        parent_node = ASBuildStateNode(
            TestState(4, "parent"), TestCost(1.0, 4.0), ASMultipleParent)
        node = ASBuildStateNode(self.state, self.cost, ASMultipleParent)

        self.assertIsNotNone(node.parent)


class TestASStoreStateNode(unittest.TestCase):
    """Test cases for ASStoreStateNode class."""

    def setUp(self):
        """Set up test fixtures."""
        self.config = TestConfig()
        self.state = TestState(5, "test")
        self.cost = TestCost(2.0, 3.0)

    def test_store_state_node_initialization(self):
        """Test ASStoreStateNode initialization."""
        node = ASStoreStateNode(self.state, self.cost, ASMultipleParent)

        # Test that the node was created successfully
        self.assertIsNotNone(node)
        self.assertIsNotNone(node.parent)

    def test_store_state_node_with_parent(self):
        """Test ASStoreStateNode with parent."""
        parent_node = ASStoreStateNode(
            TestState(4, "parent"), TestCost(1.0, 4.0), ASMultipleParent)
        node = ASStoreStateNode(self.state, self.cost, ASMultipleParent)

        self.assertIsNotNone(node.parent)


class TestASParentManager(unittest.TestCase):
    """Test cases for ASParentManager classes."""

    def setUp(self):
        """Set up test fixtures."""
        self.node1 = MockASStateNode(TestState(1, "node1"), 0.0, 9.0)
        self.node2 = MockASStateNode(TestState(2, "node2"), 1.0, 8.0)
        self.transition = TestTransition("increment", 1.0)
        self.cost = TestCost(1.0, 8.0)

    def test_parent_entry_initialization(self):
        """Test ParentEntry initialization."""
        entry = ParentEntry(self.node1, self.transition, self.cost)

        self.assertEqual(entry.parent, self.node1)
        self.assertEqual(entry.transition, self.transition)
        self.assertEqual(entry.cost, self.cost)

    def test_as_parent_manager_initialization(self):
        """Test ASParentManager initialization."""
        manager = ASMultipleParent()

        self.assertEqual(len(manager.parents), 0)

    def test_as_parent_manager_add_parent(self):
        """Test ASParentManager add_parent method."""
        manager = ASMultipleParent()
        manager.add_parent(self.node1, self.cost, self.transition)

        self.assertEqual(len(manager.parents), 1)
        self.assertEqual(manager.parents[0].parent, self.node1)
        self.assertEqual(manager.parents[0].transition, self.transition)
        self.assertEqual(manager.parents[0].cost, self.cost)

    def test_as_parent_manager_get_best_parent(self):
        """Test ASParentManager get_best_parent method."""
        manager = ASMultipleParent()
        manager.add_parent(self.node1, self.cost, self.transition)

        best_parent, best_transition, best_cost = manager.get_best_parent_tuple()

        self.assertEqual(best_parent, self.node1)
        self.assertEqual(best_transition, self.transition)
        self.assertEqual(best_cost, self.cost)

    def test_as_parent_manager_get_best_parent_empty(self):
        """Test ASParentManager get_best_parent with empty parents."""
        manager = ASMultipleParent()

        result = manager.get_best_parent_tuple()

        self.assertIsNone(result[0])
        self.assertIsNone(result[1])
        self.assertIsNone(result[2])


class TestASMultipleParent(unittest.TestCase):
    """Test cases for ASMultipleParent class."""

    def setUp(self):
        """Set up test fixtures."""
        self.node1 = MockASStateNode(TestState(1, "node1"), 0.0, 9.0)
        self.node2 = MockASStateNode(TestState(2, "node2"), 1.0, 8.0)
        self.transition1 = TestTransition("increment", 1.0)
        self.transition2 = TestTransition("double", 2.0)
        self.cost1 = TestCost(1.0, 8.0)
        self.cost2 = TestCost(2.0, 7.0)

    def test_multiple_parent_initialization(self):
        """Test ASMultipleParent initialization."""
        manager = ASMultipleParent()

        self.assertEqual(len(manager.parents), 0)

    def test_multiple_parent_add_parents(self):
        """Test ASMultipleParent with multiple parents."""
        manager = ASMultipleParent()
        manager.add_parent(self.node1, self.cost1, self.transition1)
        manager.add_parent(self.node2, self.cost2, self.transition2)

        self.assertEqual(len(manager.parents), 2)

    def test_multiple_parent_get_best_parent(self):
        """Test ASMultipleParent get_best_parent selects lowest cost."""
        manager = ASMultipleParent()
        manager.add_parent(self.node1, self.cost1, self.transition1)
        manager.add_parent(self.node2, self.cost2, self.transition2)

        best_parent, best_transition, best_cost = manager.get_best_parent_tuple()

        # Should select the one with lower f_cost (cost1 has f_cost=9.0, cost2 has f_cost=9.0)
        # In case of tie, should return the first one added
        self.assertEqual(best_parent, self.node1)
        self.assertEqual(best_transition, self.transition1)
        self.assertEqual(best_cost, self.cost1)


class TestASSingleParent(unittest.TestCase):
    """Test cases for ASSingleParent class."""

    def setUp(self):
        """Set up test fixtures."""
        self.node1 = MockASStateNode(TestState(1, "node1"), 0.0, 9.0)
        self.node2 = MockASStateNode(TestState(2, "node2"), 1.0, 8.0)
        self.transition1 = TestTransition("increment", 1.0)
        self.transition2 = TestTransition("double", 2.0)
        self.cost1 = TestCost(1.0, 8.0)
        self.cost2 = TestCost(2.0, 7.0)

    def test_single_parent_initialization(self):
        """Test ASSingleParent initialization."""
        manager = ASSingleParent()

        self.assertIsNone(manager.parent)
        self.assertIsNone(manager.transition)
        self.assertIsNone(manager.cost)

    def test_single_parent_add_parent(self):
        """Test ASSingleParent add_parent method."""
        manager = ASSingleParent()
        manager.add_parent(self.node1, self.cost1, self.transition1)

        self.assertEqual(manager.parent, self.node1)
        self.assertEqual(manager.transition, self.transition1)
        self.assertEqual(manager.cost, self.cost1)

    def test_single_parent_replace_parent(self):
        """Test ASSingleParent replaces existing parent."""
        manager = ASSingleParent()
        manager.add_parent(self.node1, self.cost1, self.transition1)
        manager.add_parent(self.node2, self.cost2, self.transition2)

        self.assertEqual(manager.parent, self.node2)
        self.assertEqual(manager.transition, self.transition2)
        self.assertEqual(manager.cost, self.cost2)

    def test_single_parent_get_best_parent(self):
        """Test ASSingleParent get_best_parent method."""
        manager = ASSingleParent()
        manager.add_parent(self.node1, self.cost1, self.transition1)

        best_parent, best_transition, best_cost = manager.get_best_parent_tuple()

        self.assertEqual(best_parent, self.node1)
        self.assertEqual(best_transition, self.transition1)
        self.assertEqual(best_cost, self.cost1)

    def test_single_parent_get_best_parent_empty(self):
        """Test ASSingleParent get_best_parent with no parent."""
        manager = ASSingleParent()

        result = manager.get_best_parent_tuple()

        self.assertIsNone(result[0])
        self.assertIsNone(result[1])
        self.assertIsNone(result[2])


class TestASOpenListManager(unittest.TestCase):
    """Test cases for ASOpenListManager classes."""

    def setUp(self):
        """Set up test fixtures."""
        self.node1 = MockASStateNode(TestState(1, "node1"), 0.0, 9.0)
        self.node2 = MockASStateNode(TestState(2, "node2"), 1.0, 8.0)
        self.node3 = MockASStateNode(TestState(3, "node3"), 2.0, 7.0)

    def test_open_list_manager_initialization(self):
        """Test ASOpenListManager initialization."""
        manager = ASVectorOpenListManager()

        self.assertEqual(len(manager.open_list), 0)

    def test_open_list_manager_add_node(self):
        """Test ASOpenListManager add_node method."""
        manager = ASVectorOpenListManager()
        manager.add_node(self.node1)

        self.assertEqual(len(manager.open_list), 1)
        self.assertEqual(manager.open_list[0], self.node1)

    def test_open_list_manager_get_best_node(self):
        """Test ASOpenListManager get_best_node method."""
        manager = ASVectorOpenListManager()
        manager.add_node(self.node1)

        best_node = manager.get_best_node()

        self.assertEqual(best_node, self.node1)
        self.assertEqual(len(manager.open_list), 0)

    def test_open_list_manager_get_best_node_empty(self):
        """Test ASOpenListManager get_best_node with empty list."""
        manager = ASVectorOpenListManager()

        with self.assertRaises(IndexError):
            result = manager.get_best_node()

    def test_open_list_manager_is_empty(self):
        """Test ASOpenListManager is_empty method."""
        manager = ASVectorOpenListManager()

        self.assertTrue(manager.is_empty())

        manager.add_node(self.node1)
        self.assertFalse(manager.is_empty())


class TestASVectorOpenListManager(unittest.TestCase):
    """Test cases for ASVectorOpenListManager class."""

    def setUp(self):
        """Set up test fixtures."""
        self.node1 = MockASStateNode(
            TestState(1, "node1"), 0.0, 9.0)  # f_cost = 9.0
        self.node2 = MockASStateNode(
            TestState(2, "node2"), 1.0, 8.0)  # f_cost = 9.0
        self.node3 = MockASStateNode(
            TestState(3, "node3"), 2.0, 6.0)  # f_cost = 8.0

    def test_vector_open_list_manager_initialization(self):
        """Test ASVectorOpenListManager initialization."""
        manager = ASVectorOpenListManager()

        self.assertEqual(len(manager.open_list), 0)

    def test_vector_open_list_manager_add_node_sorted(self):
        """Test ASVectorOpenListManager maintains sorted order."""
        manager = ASVectorOpenListManager()
        manager.add_node(self.node1)  # f_cost = 9.0
        manager.add_node(self.node3)  # f_cost = 8.0 (should be first)
        manager.add_node(self.node2)  # f_cost = 9.0

        # Should be sorted by f_cost, then by g_cost
        self.assertEqual(manager.open_list[0], self.node3)  # lowest f_cost
        # same f_cost, lower g_cost
        self.assertEqual(manager.open_list[1], self.node1)
        # same f_cost, higher g_cost
        self.assertEqual(manager.open_list[2], self.node2)

    def test_vector_open_list_manager_get_best_node(self):
        """Test ASVectorOpenListManager get_best_node returns lowest cost."""
        manager = ASVectorOpenListManager()
        manager.add_node(self.node1)
        manager.add_node(self.node3)
        manager.add_node(self.node2)

        best_node = manager.get_best_node()

        self.assertEqual(best_node, self.node3)  # lowest f_cost
        self.assertEqual(len(manager.open_list), 2)


class TestASPriorityQueueOpenListManager(unittest.TestCase):
    """Test cases for ASPriorityQueueOpenListManager class."""

    def setUp(self):
        """Set up test fixtures."""
        self.node1 = MockASStateNode(
            TestState(1, "node1"), 0.0, 9.0)  # f_cost = 9.0
        self.node2 = MockASStateNode(
            TestState(2, "node2"), 1.0, 8.0)  # f_cost = 9.0
        self.node3 = MockASStateNode(
            TestState(3, "node3"), 2.0, 6.0)  # f_cost = 8.0

    def test_priority_queue_open_list_manager_initialization(self):
        """Test ASPriorityQueueOpenListManager initialization."""
        manager = ASPriorityQueueOpenListManager()

        self.assertEqual(len(manager.open_list), 0)

    def test_priority_queue_open_list_manager_add_node(self):
        """Test ASPriorityQueueOpenListManager add_node method."""
        manager = ASPriorityQueueOpenListManager()
        manager.add_node(self.node1)

        self.assertEqual(len(manager.open_list), 1)

    def test_priority_queue_open_list_manager_get_best_node(self):
        """Test ASPriorityQueueOpenListManager get_best_node returns lowest cost."""
        manager = ASPriorityQueueOpenListManager()
        manager.add_node(self.node1)
        manager.add_node(self.node3)
        manager.add_node(self.node2)

        best_node = manager.get_best_node()

        self.assertEqual(best_node, self.node3)  # lowest f_cost
        self.assertEqual(len(manager.open_list), 2)


class TestASBinaryTreeOpenListManager(unittest.TestCase):
    """Test cases for ASBinaryTreeOpenListManager class."""

    def setUp(self):
        """Set up test fixtures."""
        self.node1 = MockASStateNode(
            TestState(1, "node1"), 0.0, 9.0)  # f_cost = 9.0
        self.node2 = MockASStateNode(
            TestState(2, "node2"), 1.0, 8.0)  # f_cost = 9.0
        self.node3 = MockASStateNode(
            TestState(3, "node3"), 2.0, 6.0)  # f_cost = 8.0

    def test_binary_tree_open_list_manager_initialization(self):
        """Test ASBinaryTreeOpenListManager initialization."""
        manager = ASBinaryTreeOpenListManager()

        self.assertEqual(len(manager.open_list), 0)

    def test_binary_tree_open_list_manager_add_node(self):
        """Test ASBinaryTreeOpenListManager add_node method."""
        manager = ASBinaryTreeOpenListManager()
        manager.add_node(self.node1)

        self.assertEqual(len(manager.open_list), 1)

    def test_binary_tree_open_list_manager_get_best_node(self):
        """Test ASBinaryTreeOpenListManager get_best_node returns lowest cost."""
        manager = ASBinaryTreeOpenListManager()
        manager.add_node(self.node1)
        manager.add_node(self.node3)
        manager.add_node(self.node2)

        best_node = manager.get_best_node()

        self.assertEqual(best_node, self.node3)  # lowest f_cost
        self.assertEqual(len(manager.open_list), 2)


class TestASDuplicateManager(unittest.TestCase):
    """Test cases for ASDuplicateManager classes."""

    def setUp(self):
        """Set up test fixtures."""
        self.state1 = TestState(1, "state1")
        self.state2 = TestState(2, "state2")
        self.node1 = MockASStateNode(self.state1, 0.0, 9.0)
        self.node2 = MockASStateNode(self.state2, 1.0, 8.0)
        self.node1_duplicate = MockASStateNode(
            self.state1, 2.0, 9.0)  # Same state, different cost

    def test_duplicate_manager_initialization(self):
        """Test ASDuplicateManager initialization."""
        manager = ASNoDuplicateManager()

        self.assertEqual(len(manager.visited_states()), 0)

    def test_duplicate_manager_is_duplicate(self):
        """Test ASDuplicateManager is_duplicate method."""
        manager = ASHashTableBuildStateDuplicateManager()

        # Should not be duplicate initially
        self.assertFalse(manager.is_duplicate(self.node1))

        # Add to visited states
        manager.add_visited_state(self.node1)

        # Should be duplicate now
        self.assertTrue(manager.is_duplicate(self.node1_duplicate))

    def test_duplicate_manager_add_visited_state(self):
        """Test ASDuplicateManager add_visited_state method."""
        manager = ASNoDuplicateManager()
        manager.add_visited_state(self.node1)

        self.assertEqual(len(manager.visited_states()), 1)
        self.assertIn(self.node1, manager.visited_states())


class TestASNoDuplicateManager(unittest.TestCase):
    """Test cases for ASNoDuplicateManager class."""

    def setUp(self):
        """Set up test fixtures."""
        self.state1 = TestState(1, "state1")
        self.node1 = MockASStateNode(self.state1, 0.0, 9.0)

    def test_no_duplicate_manager_initialization(self):
        """Test ASNoDuplicateManager initialization."""
        manager = ASNoDuplicateManager()

        self.assertEqual(len(manager.visited_states()), 0)

    def test_no_duplicate_manager_is_duplicate_always_false(self):
        """Test ASNoDuplicateManager is_duplicate always returns False."""
        manager = ASNoDuplicateManager()

        self.assertFalse(manager.is_duplicate(self.node1))

        manager.add_visited_state(self.node1)

        # Still returns False even after adding
        self.assertFalse(manager.is_duplicate(self.node1))

    def test_no_duplicate_manager_add_visited_state(self):
        """Test ASNoDuplicateManager add_visited_state method."""
        manager = ASNoDuplicateManager()
        manager.add_visited_state(self.node1)

        self.assertEqual(len(manager.visited_states()), 1)
        self.assertIn(self.node1, manager.visited_states())


class TestASHashTableBuildStateDuplicateManager(unittest.TestCase):
    """Test cases for ASHashTableBuildStateDuplicateManager class."""

    def setUp(self):
        """Set up test fixtures."""
        self.state1 = TestState(1, "state1")
        self.state2 = TestState(2, "state2")
        self.node1 = MockASStateNode(self.state1, 0.0, 9.0)
        self.node2 = MockASStateNode(self.state2, 1.0, 8.0)
        self.node1_duplicate = MockASStateNode(self.state1, 2.0, 9.0)

    def test_hash_table_build_state_duplicate_manager_initialization(self):
        """Test ASHashTableBuildStateDuplicateManager initialization."""
        manager = ASHashTableBuildStateDuplicateManager()

        self.assertEqual(len(manager.visited_states()), 0)

    def test_hash_table_build_state_duplicate_manager_is_duplicate(self):
        """Test ASHashTableBuildStateDuplicateManager is_duplicate method."""
        manager = ASHashTableBuildStateDuplicateManager()

        # Should not be duplicate initially
        self.assertFalse(manager.is_duplicate(self.node1))

        # Add to visited states
        manager.add_visited_state(self.node1)

        # Should be duplicate now
        self.assertTrue(manager.is_duplicate(self.node1_duplicate))

    def test_hash_table_build_state_duplicate_manager_add_visited_state(self):
        """Test ASHashTableBuildStateDuplicateManager add_visited_state method."""
        manager = ASHashTableBuildStateDuplicateManager()
        manager.add_visited_state(self.node1)

        self.assertEqual(len(manager.visited_states()), 1)
        self.assertIn(self.node1, manager.visited_states())


class TestASHashTableStoreStateDuplicateManager(unittest.TestCase):
    """Test cases for ASHashTableStoreStateDuplicateManager class."""

    def setUp(self):
        """Set up test fixtures."""
        self.state1 = TestState(1, "state1")
        self.state2 = TestState(2, "state2")
        self.node1 = MockASStateNode(self.state1, 0.0, 9.0)
        self.node2 = MockASStateNode(self.state2, 1.0, 8.0)
        self.node1_duplicate = MockASStateNode(self.state1, 2.0, 9.0)

    def test_hash_table_store_state_duplicate_manager_initialization(self):
        """Test ASHashTableStoreStateDuplicateManager initialization."""
        manager = ASHashTableStoreStateDuplicateManager()

        self.assertEqual(len(manager.visited_states()), 0)

    def test_hash_table_store_state_duplicate_manager_is_duplicate(self):
        """Test ASHashTableStoreStateDuplicateManager is_duplicate method."""
        manager = ASHashTableStoreStateDuplicateManager()

        # Should not be duplicate initially
        self.assertFalse(manager.is_duplicate(self.node1))

        # Add to visited states
        manager.add_visited_state(self.node1)

        # Should be duplicate now
        self.assertTrue(manager.is_duplicate(self.node1_duplicate))

    def test_hash_table_store_state_duplicate_manager_add_visited_state(self):
        """Test ASHashTableStoreStateDuplicateManager add_visited_state method."""
        manager = ASHashTableStoreStateDuplicateManager()
        manager.add_visited_state(self.node1)

        self.assertEqual(len(manager.visited_states()), 1)
        self.assertIn(self.node1, manager.visited_states())


if __name__ == '__main__':
    unittest.main()
