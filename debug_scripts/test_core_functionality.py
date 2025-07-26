#!/usr/bin/env python3
"""
Core functionality test for SpearOfAdun.
Demonstrates the genetic algorithm working without any UI components.
"""

from ga_sc.GA.engine import GAEngine
from ga_sc.SC2.race_manager import race_manager
from ga_sc.SC2.engine import SC2Engine
from ga_sc.SC2.version import SC2Version
from ga_sc.SC2.race_types import RaceType
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))


def test_core_ga_functionality():
    """Test core genetic algorithm functionality without UI."""
    print("Testing Core Genetic Algorithm Functionality")
    print("=" * 50)

    # Initialize engines
    version = SC2Version("Wings of Liberty", "1.0.0")
    sc2_engine = SC2Engine(version)
    ga_engine = GAEngine(sc2_engine)

    print("✅ Engines initialized successfully")

    # Configure GA engine
    ga_engine.set_population_size(50)
    ga_engine.set_generations(10)
    ga_engine.set_mutation_rate(0.1)
    ga_engine.set_crossover_rate(0.8)
    ga_engine.set_race(RaceType.PROTOSS)

    print("✅ GA engine configured")

    # Set target data
    target_data = {
        "target_time": 300.0,
        "target_supply": 100,
        "units": {"Zealot": 10, "Stalker": 5},
        "buildings": {"Gateway": 3, "CyberneticsCore": 1},
        "waypoints": [
            {
                "time": 120.0,
                "supply": 50,
                "units": {"Zealot": 5},
                "buildings": {"Gateway": 2}
            }
        ]
    }

    ga_engine.set_target(target_data)
    print("✅ Target data set")

    # Run optimization
    print("Running optimization...")
    results = ga_engine.optimize()

    # Display results
    print(f"✅ Optimization completed!")
    print(f"   Best fitness: {results['best_fitness']:.3f}")
    print(f"   Generations: {results['generations']}")
    print(f"   Time taken: {results['time_taken']:.2f} seconds")
    print(f"   Race: {results['race_type']}")

    if results['best_chromosome']:
        print(
            f"   Best chromosome has {len(results['best_chromosome']['genes'])} commands")

    print("\n🎉 Core functionality test completed successfully!")
    return True


def test_race_specific_features():
    """Test race-specific features without UI."""
    print("\nTesting Race-Specific Features")
    print("=" * 50)

    version = SC2Version("Wings of Liberty", "1.0.0")
    sc2_engine = SC2Engine(version)

    # Test each race
    for race_type in [RaceType.PROTOSS, RaceType.TERRAN, RaceType.ZERG]:
        print(f"\nTesting {race_type.value}:")

        # Get race info
        race_info = race_manager.get_race_info(race_type)
        print(f"  ✅ Race info loaded: {race_info.get_name()}")

        # Get units
        units = race_info.get_units()
        print(f"  ✅ Units available: {len(units)}")

        # Get buildings
        buildings = race_info.get_buildings()
        print(f"  ✅ Buildings available: {len(buildings)}")

        # Get mechanics
        mechanics = race_info.get_mechanics()
        print(f"  ✅ Race mechanics: {len(mechanics)}")

    print("\n🎉 Race-specific features test completed successfully!")
    return True


def main():
    """Main test function."""
    print("SpearOfAdun Core Functionality Test")
    print("=" * 60)
    print("This test demonstrates that the genetic algorithm works")
    print("completely independently of any UI components.\n")

    try:
        # Test core GA functionality
        test_core_ga_functionality()

        # Test race-specific features
        test_race_specific_features()

        print("\n" + "=" * 60)
        print("🎉 ALL TESTS PASSED!")
        print("The genetic algorithm works perfectly without any UI!")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
