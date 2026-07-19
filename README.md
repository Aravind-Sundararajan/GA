# SpearOfAdun Python Port

A Python port of SpearOfAdun, a StarCraft 2 build order optimizer, using PySide6 for the GUI and genetic algorithms for optimization.

## Overview

SpearOfAdun is a tool for optimizing StarCraft 2 build orders using genetic algorithms. This Python port maintains the core functionality of the original C++ application while providing a modern Python interface.

## Features

- **MDI Interface**: Multiple Document Interface for managing multiple build order optimizations
- **Genetic Algorithm Optimization**: Uses genetic algorithms to find optimal build orders
- **StarCraft 2 Simulation**: Simulates game state and command execution
- **Multi-Race Support**: Supports Protoss, Terran, and Zerg races
- **Configurable Targets**: Set target units, buildings, supply, and timing
- **Real-time Progress**: View optimization progress in real-time
- **File I/O**: Save and load build order configurations

## Installation

### Prerequisites

- Python 3.13+
- Poetry (for dependency management)

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd GA
```

2. Install dependencies using Poetry:
```bash
poetry install
```

3. Run the application:
```bash
poetry run spearofadun
```

Or alternatively:
```bash
python main.py
```

## Usage

### Basic Workflow

1. **Select Game Version**: Choose the StarCraft 2 version you want to optimize for
2. **Create New Build Order**: Click "New" or select a specific race from the File menu
3. **Configure Target**: Set your target units, buildings, supply, and timing
4. **Add Waypoints**: Define intermediate goals for the optimization
5. **Configure Settings**: Adjust genetic algorithm parameters and game settings
6. **Start Optimization**: Click "Start Optimization" to begin the genetic algorithm
7. **View Results**: Monitor progress and view the best build order found

### Configuration Options

#### Target Configuration
- **Race**: Protoss, Terran, or Zerg
- **Target Time**: Desired completion time
- **Target Supply**: Desired supply count
- **Units/Buildings**: Specific units and buildings to achieve

#### Genetic Algorithm Settings
- **Population Size**: Number of individuals in each generation
- **Generations**: Number of generations to run
- **Mutation Rate**: Probability of mutation
- **Crossover Rate**: Probability of crossover

#### Game Settings
- **Max Time**: Maximum simulation time
- **Max APM**: Maximum actions per minute
- **Scouting**: Configure scouting worker behavior

## Architecture

The application is organized into several key components:

### Core Application
- `SpearOfAdunApp`: Main application class
- `MainWindow`: MDI parent window
- `ChildWindow`: Individual build order optimization windows

### StarCraft 2 Engine
- `SC2Engine`: Main game simulation engine
- `SC2State`: Game state representation
- `SC2Command`: Command execution system
- `SC2Target`: Optimization target definition

### Genetic Algorithm
- `GAEngine`: Genetic algorithm optimization engine
- `GAChromosome`: Individual solution representation
- `GAPopulation`: Population management
- `GAConfiguration`: Algorithm parameters

### Data Structures
- `SC2Version`: Game version information
- `SC2RaceInfo`: Race-specific data
- Various supporting classes for game mechanics

## Development

### Project Structure

```
GA/
├── ga_sc/                    # Main package
│   ├── __init__.py
│   ├── application.py        # Main application
│   ├── main_window.py        # MDI parent window
│   ├── child_window.py       # Build order windows
│   ├── SC2/                  # StarCraft 2 engine
│   │   ├── __init__.py
│   │   ├── engine.py
│   │   ├── state.py
│   │   ├── command.py
│   │   ├── target.py
│   │   ├── version.py
│   │   └── race_info.py
│   ├── GA/                   # Genetic algorithm
│   │   ├── __init__.py
│   │   ├── engine.py
│   │   ├── chromosome.py
│   │   ├── population.py
│   │   └── configuration.py
│   ├── base/                 # Base utilities
│   ├── widgets/              # UI widgets
│   └── AStar/                # Pathfinding (future)
├── tests/                    # Unit and integration tests
│   ├── __init__.py
│   ├── api/                  # API/Core functionality tests
│   │   ├── __init__.py
│   │   ├── test_astar.py                    # A* algorithm tests
│   │   ├── test_astar_comprehensive.py      # Comprehensive A* tests
│   │   ├── test_astar_integration.py        # A* integration tests
│   │   ├── test_data_loader.py              # Data loading tests
│   │   ├── test_ga_engine.py                # GA engine tests
│   │   ├── test_sc2_command.py              # SC2 command tests
│   │   ├── test_sc2_command_extended.py     # Extended SC2 command tests
│   │   ├── test_sc2_command_integration.py  # SC2 command integration tests
│   │   ├── test_sc2_state.py                # SC2 state tests
│   │   ├── test_tokenizer.py                # Tokenizer tests
│   │   └── test_village.py                  # Village tests
│   └── ui/                   # UI/Integration tests
│       ├── __init__.py
│       └── test_integration.py              # UI integration tests
├── debug_scripts/            # Development debugging scripts
│   ├── README.md
│   └── test_*.py            # Various debug scripts
├── main.py                   # Entry point
├── run_tests.py             # Test runner
├── pyproject.toml           # Project configuration
└── README.md               # This file
```

### Adding New Features

1. **New Commands**: Extend `SC2Command` class and add execution logic
2. **New Units/Buildings**: Add to cost tables in `SC2Command`
3. **New Races**: Extend `SC2RaceInfo` and add race-specific data
4. **UI Improvements**: Modify PySide6 widgets in window classes

### Testing

The project uses Python's built-in `unittest` framework for testing.

#### Running Tests

```bash
# Run all tests
python run_tests.py

# Run specific test categories
python run_tests.py --api              # API tests only
python run_tests.py --ui               # UI tests only
python run_tests.py --unit             # Unit tests only (API tests)
python run_tests.py --integration      # Integration tests only (UI tests)
python run_tests.py --ga-engine        # GA engine tests only
python run_tests.py --astar            # A* tests only
python run_tests.py --sc2              # SC2 tests only

# List available debug scripts
python run_tests.py --list-debug
```

#### Test Structure

- `tests/api/` - API/Core functionality tests using unittest framework
- `tests/ui/` - UI/Integration tests using unittest framework
- `debug_scripts/` - Development and debugging scripts (not part of formal testing)

#### Test Categories

- **API Tests**: Core functionality, algorithms, data structures
  - A* Algorithm: Pathfinding and optimization
  - GA Engine: Genetic algorithm implementation
  - SC2 Commands: StarCraft 2 command processing
  - SC2 State: Game state management
  - Data Loading: File and data processing
  - Tokenizer: Text processing utilities
  - Village: Village simulation logic

- **UI Tests**: User interface and integration
  - Integration Tests: End-to-end application testing
  - Widget Testing: UI component validation
  - Event Handling: User interaction testing

- **Component-Specific Tests**:
  - GA Engine Tests: Genetic algorithm functionality
  - A* Tests: Pathfinding algorithm tests
  - SC2 Tests: StarCraft 2 specific functionality

## Differences from Original C++ Version

### Implemented Features
- ✅ Basic MDI interface
- ✅ Genetic algorithm framework
- ✅ StarCraft 2 simulation engine
- ✅ Multi-race support
- ✅ Target configuration
- ✅ Real-time progress updates

### Planned Features
- 🔄 A* pathfinding integration
- 🔄 Advanced unit/building data
- 🔄 File format compatibility
- 🔄 Advanced scouting simulation
- 🔄 Performance optimizations

### Technical Differences
- **Language**: Python instead of C++
- **GUI Framework**: PySide6 instead of wxWidgets
- **Memory Management**: Python garbage collection instead of manual memory pools
- **Threading**: QThread instead of custom thread pool
- **Data Structures**: Python dataclasses instead of C++ classes

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the same license as the original SpearOfAdun project.

## Acknowledgments

- Original SpearOfAdun developers for the C++ implementation
- PySide6 team for the Qt bindings
- StarCraft 2 community for game mechanics knowledge
