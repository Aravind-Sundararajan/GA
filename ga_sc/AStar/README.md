# A* Pathfinding Module

This module provides A* pathfinding algorithms for build order optimization in StarCraft 2, corresponding to the original SCFusion C++ implementation.

## Overview

The A* module implements the A* search algorithm for finding optimal paths through state spaces, particularly for optimizing build orders. It provides a flexible, generic framework that can be adapted to various optimization problems.

## Core Components

### 1. ASEngine
The main A* search engine that orchestrates the pathfinding algorithm.

**Features:**
- Generic implementation supporting different state types
- Configurable search parameters
- Debug output capabilities
- Statistics tracking
- Stop/resume functionality

**Usage:**
```python
from ga_sc.AStar import ASEngine, ASBuildStateNode, ASMultipleParent, ASVectorOpenListManager, ASHashTableBuildStateDuplicateManager

# Create components
node_class = ASBuildStateNode
parent_class = ASMultipleParent
duplicate_manager = ASHashTableBuildStateDuplicateManager()
open_list_manager = ASVectorOpenListManager()

# Create engine
engine = ASEngine(config, node_class, parent_class, duplicate_manager, open_list_manager)

# Add initial state
engine.add_initial_state(initial_state)

# Run search
final_node = engine.run()
```

### 2. State Nodes

#### ASBuildStateNode
Reconstructs states by following parent chains and applying transitions backwards.

**Use when:**
- Memory efficiency is important
- States can be reconstructed from transitions
- Build order optimization

#### ASStoreStateNode
Stores complete states directly for faster access.

**Use when:**
- State reconstruction is expensive
- Memory is not a constraint
- Fast state access is needed

### 3. Parent Managers

#### ASMultipleParent
Allows nodes to have multiple parents, keeping track of the best path.

**Features:**
- Multiple path tracking
- Best path selection
- Flexible parent relationships

#### ASSingleParent
Simpler implementation with only one parent per node.

**Features:**
- Memory efficient
- Simple implementation
- Single path tracking

### 4. Open List Managers

#### ASVectorOpenListManager
Uses a sorted list with binary search insertion.

**Performance:**
- O(log n) insertion
- O(1) removal
- O(n) re-sorting

#### ASPriorityQueueOpenListManager
Uses a heap-based priority queue.

**Performance:**
- O(log n) insertion
- O(log n) removal
- O(n) re-sorting (inefficient)

#### ASBinaryTreeOpenListManager
Uses binary search tree operations.

**Performance:**
- O(log n) insertion
- O(1) removal
- O(log n) re-sorting

### 5. Duplicate Managers

#### ASHashTableBuildStateDuplicateManager
Hash table-based duplicate detection for build states.

#### ASHashTableStoreStateDuplicateManager
Hash table-based duplicate detection for stored states.

#### ASNoDuplicateManager
No duplicate detection (all states treated as unique).

#### ASAdvancedDuplicateManager
Configurable duplicate detection with multiple strategies.

## Usage Examples

### Basic Build Order Optimization

```python
from ga_sc.AStar import *

# Define your state class
class BuildState:
    def __init__(self):
        self.buildings = []
        self.units = []
        self.resources = {'minerals': 50, 'gas': 0}
        
    def calculate_expected_cost(self, config):
        # Implement heuristic for remaining cost
        return len(self.buildings) * 10
        
    def get_transitions(self, config):
        # Return possible build actions
        return ['build_supply', 'build_worker', 'build_barracks']
        
    def apply_transition(self, config, current_cost, transition):
        # Apply the transition and return new cost
        new_cost = current_cost + 10  # Example
        # Update state based on transition
        return new_cost
        
    def is_completed(self, config):
        # Check if build order is complete
        return len(self.buildings) >= config.target_buildings

# Create A* engine
config = BuildConfig(target_buildings=10)
engine = ASEngine(
    config=config,
    node_class=ASBuildStateNode,
    parent_class=ASMultipleParent,
    duplicate_manager=ASHashTableBuildStateDuplicateManager(),
    open_list_manager=ASVectorOpenListManager()
)

# Add initial state
initial_state = BuildState()
engine.add_initial_state(initial_state)

# Run optimization
final_node = engine.run()

if final_node:
    print(f"Optimal build order found with cost: {final_node.get_cost()}")
    # Extract build order from final_node
else:
    print("No solution found")
```

### Advanced Configuration

```python
# Enable debug output
engine.set_debug_output(True)

# Get search statistics
stats = engine.get_statistics()
print(f"Nodes explored: {stats['nodes_explored']}")
print(f"Nodes in open list: {stats['nodes_in_open_list']}")
print(f"Solution found: {stats['solution_found']}")
```

## Performance Considerations

### Memory Usage
- **ASBuildStateNode**: Lower memory usage, higher CPU for state reconstruction
- **ASStoreStateNode**: Higher memory usage, lower CPU for state access
- **ASMultipleParent**: Higher memory usage, more flexible
- **ASSingleParent**: Lower memory usage, simpler

### Speed
- **ASVectorOpenListManager**: Good for small to medium problems
- **ASPriorityQueueOpenListManager**: Good for large problems with infrequent re-sorting
- **ASBinaryTreeOpenListManager**: Good balance for most problems

### Duplicate Detection
- **Hash table managers**: Fast lookup, potential hash collisions
- **No duplicate manager**: Fastest, but may explore duplicate states
- **Advanced duplicate manager**: Most accurate, configurable performance

## Integration with GA Module

The A* module can be integrated with the Genetic Algorithm module for hybrid optimization:

```python
from ga_sc.GA import GAEngine
from ga_sc.AStar import ASEngine

# Use A* to find optimal build orders
astar_engine = ASEngine(...)
optimal_build_order = astar_engine.run()

# Use GA to optimize parameters
ga_engine = GAEngine()
ga_engine.set_build_order(optimal_build_order)
ga_engine.optimize()
```

## Original SCFusion Correspondence

| Python Class | C++ File | Purpose |
|--------------|----------|---------|
| `ASEngine` | `ASEngine.h` | Core A* algorithm |
| `ASBuildStateNode` | `ASBuildStateNode.h` | Build state representation |
| `ASStoreStateNode` | `ASStoreStateNode.h` | Stored state representation |
| `ASMultipleParent` | `ASMultipleParent.h` | Multiple parent tracking |
| `ASSingleParent` | `ASSingleParent.h` | Single parent tracking |
| `ASVectorOpenListManager` | `ASVectorOpenListManager.h` | Vector-based open list |
| `ASHashTableBuildStateDuplicateManager` | `ASHashTableBuildStateDuplicateManager.h` | Build state duplicates |
| `ASHashTableStoreStateDuplicateManager` | `ASHashTableStoreStateDuplicateManager.h` | Stored state duplicates |

## Future Enhancements

1. **Parallel A***: Multi-threaded search for large problems
2. **Incremental A***: Efficient updates for dynamic problems
3. **Weighted A***: Configurable heuristic weights
4. **Memory-bounded A***: Limited memory usage for large searches
5. **Real-time A***: Time-bounded search for real-time applications

## Notes

- The module is designed to be generic and extensible
- All components use type hints for better IDE support
- Performance characteristics depend on the specific problem and configuration
- Debug output can be enabled for algorithm analysis
- Statistics are available for performance monitoring 