#!/usr/bin/env python3
"""
Demonstration script for the village module.

This script shows how to use the GAVillage and VillageManager classes
for multi-threaded genetic algorithm optimization.
"""

import time
from ga_sc.GA.Village import GAVillage, VillageManager, VillageStats
from ga_sc.GA.configuration import GAConfiguration
from ga_sc.GA.chromosome import GAChromosome


def demo_village_stats():
    """Demonstrate VillageStats functionality."""
    print("=== VillageStats Demo ===")

    # Create a chromosome
    chromosome = GAChromosome()
    chromosome.add_command(
        {"type": "build_unit", "unit": "Zealot", "time": 10.0})
    chromosome.add_command(
        {"type": "build_building", "building": "Gateway", "time": 20.0})

    # Create stats
    stats = VillageStats(
        population_count=50,
        evolution=100,
        stagnation_count=5,
        game_count=5000,
        best_fitness=0.85,
        best_chromosome=chromosome
    )

    print(f"Population count: {stats.population_count}")
    print(f"Evolution: {stats.evolution}")
    print(f"Stagnation count: {stats.stagnation_count}")
    print(f"Game count: {stats.game_count}")
    print(f"Best fitness: {stats.best_fitness}")
    print(f"Best chromosome genes: {len(stats.best_chromosome.get_genes())}")
    print()


def demo_village_creation():
    """Demonstrate GAVillage creation and basic functionality."""
    print("=== GAVillage Demo ===")

    # Create configuration
    config = GAConfiguration(
        population_size=20,
        generations=10,
        mutation_rate=0.1,
        crossover_rate=0.8
    )

    # Create village
    village = GAVillage(
        config=config,
        stagnation_limit=5,
        population_limit=20,
        initial_population=10
    )

    print(f"Village stagnation limit: {village.get_stagnation_limit()}")
    print(f"Village population limit: {village.population_limit}")
    print(f"Village initial population: {village.initial_population}")
    print(f"Village is running: {village.is_running()}")
    print()


def demo_village_manager():
    """Demonstrate VillageManager functionality."""
    print("=== VillageManager Demo ===")

    # Create configuration
    config = GAConfiguration(
        population_size=20,
        generations=10,
        mutation_rate=0.1,
        crossover_rate=0.8
    )

    # Create manager
    manager = VillageManager(config, stagnation_limit=10)

    # Add villages
    village1 = manager.add_village(20, 10)
    village2 = manager.add_village(25, 12)
    village3 = manager.add_village(30, 15)

    print(f"Manager village count: {manager.get_village_count()}")
    print(f"Village 1 population limit: {village1.population_limit}")
    print(f"Village 2 population limit: {village2.population_limit}")
    print(f"Village 3 population limit: {village3.population_limit}")
    print()


def demo_chromosome_operations():
    """Demonstrate chromosome operations used in villages."""
    print("=== Chromosome Operations Demo ===")

    # Create chromosomes
    parent1 = GAChromosome()
    parent1.add_command({"type": "build_unit", "unit": "Zealot", "time": 10.0})
    parent1.add_command(
        {"type": "build_building", "building": "Gateway", "time": 20.0})
    parent1.set_fitness(0.7)

    parent2 = GAChromosome()
    parent2.add_command(
        {"type": "build_unit", "unit": "Stalker", "time": 15.0})
    parent2.add_command({"type": "research_upgrade",
                        "upgrade": "GroundWeapons", "time": 25.0})
    parent2.set_fitness(0.8)

    print(f"Parent 1 fitness: {parent1.get_fitness()}")
    print(f"Parent 1 genes: {len(parent1.get_genes())}")
    print(f"Parent 2 fitness: {parent2.get_fitness()}")
    print(f"Parent 2 genes: {len(parent2.get_genes())}")

    # Demonstrate crossover
    child = GAChromosome()
    genes1 = parent1.get_genes()
    genes2 = parent2.get_genes()

    if genes1 and genes2:
        crossover_point = min(len(genes1), len(genes2)) // 2
        child.genes = genes1[:crossover_point].copy()
        child.genes.extend(genes2[crossover_point:].copy())

    print(f"Child genes: {len(child.get_genes())}")
    print()


def main():
    """Run all demonstrations."""
    print("Village Module Demonstration")
    print("=" * 40)
    print()

    try:
        demo_village_stats()
        demo_village_creation()
        demo_village_manager()
        demo_chromosome_operations()

        print("All demonstrations completed successfully!")
        print("The village module is working correctly.")

    except Exception as e:
        print(f"Error during demonstration: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
