"""
Tests for the village module.

This module tests the multi-threaded genetic algorithm village functionality,
including stagnation detection, thread-safe fitness tracking, and village management.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock

from ga_sc.GA.Village import GAVillage, VillageManager, VillageStats
from ga_sc.GA.configuration import GAConfiguration
from ga_sc.GA.chromosome import GAChromosome
from ga_sc.GA.population import GAPopulation


class TestVillageStats(unittest.TestCase):
    """Test the VillageStats class."""

    def test_village_stats_creation(self):
        """Test creating VillageStats with default values."""
        stats = VillageStats()
        self.assertEqual(stats.population_count, 0)
        self.assertEqual(stats.evolution, 0)
        self.assertEqual(stats.stagnation_count, 0)
        self.assertEqual(stats.game_count, 0)
        self.assertEqual(stats.best_fitness, 0.0)
        self.assertIsNone(stats.best_chromosome)

    def test_village_stats_with_values(self):
        """Test creating VillageStats with specific values."""
        chromosome = GAChromosome()
        chromosome.add_command(
            {"type": "build_unit", "unit": "Zealot", "time": 10.0})

        stats = VillageStats(
            population_count=50,
            evolution=100,
            stagnation_count=5,
            game_count=5000,
            best_fitness=0.85,
            best_chromosome=chromosome
        )

        self.assertEqual(stats.population_count, 50)
        self.assertEqual(stats.evolution, 100)
        self.assertEqual(stats.stagnation_count, 5)
        self.assertEqual(stats.game_count, 5000)
        self.assertEqual(stats.best_fitness, 0.85)
        self.assertEqual(stats.best_chromosome, chromosome)


class TestGAVillage(unittest.TestCase):
    """Test the GAVillage class."""

    def setUp(self):
        """Set up test fixtures."""
        self.config = GAConfiguration(
            population_size=20,
            generations=10,
            mutation_rate=0.1,
            crossover_rate=0.8
        )
        self.village = GAVillage(
            config=self.config,
            stagnation_limit=5,
            population_limit=20,
            initial_population=10
        )

    def test_village_initialization(self):
        """Test village initialization."""
        self.assertEqual(self.village.stagnation_limit, 5)
        self.assertEqual(self.village.population_limit, 20)
        self.assertEqual(self.village.initial_population, 10)
        self.assertTrue(self.village.recalc_elite_fitness)
        self.assertFalse(self.village.running)
        self.assertTrue(self.village.continue_running)
        self.assertEqual(self.village.evolution, 0)
        self.assertEqual(self.village.best_fitness, 0.0)
        self.assertIsNone(self.village.best_chromosome)

    def test_create_random_chromosome(self):
        """Test creating random chromosomes."""
        chromosome = self.village._create_random_chromosome()
        self.assertIsInstance(chromosome, GAChromosome)
        self.assertGreater(len(chromosome.get_genes()), 0)

    def test_create_random_gene(self):
        """Test creating random genes."""
        gene = self.village._create_random_gene()
        self.assertIn("type", gene)
        self.assertIn("time", gene)
        self.assertIn(gene["type"], ["build_unit",
                      "build_building", "research_upgrade"])

    def test_select_parent(self):
        """Test parent selection."""
        # Create a mock population with chromosomes
        self.village.population = GAPopulation(5)
        for i in range(5):
            chromosome = GAChromosome()
            chromosome.add_command(
                {"type": "build_unit", "unit": "Zealot", "time": i})
            chromosome.set_fitness(i * 0.1)  # Different fitness values
            self.village.population.set_chromosome(i, chromosome)

        parent = self.village._select_parent()
        self.assertIsInstance(parent, GAChromosome)

    def test_crossover(self):
        """Test crossover operation."""
        parent1 = GAChromosome()
        parent1.add_command(
            {"type": "build_unit", "unit": "Zealot", "time": 10.0})
        parent1.add_command(
            {"type": "build_building", "building": "Gateway", "time": 20.0})

        parent2 = GAChromosome()
        parent2.add_command(
            {"type": "build_unit", "unit": "Stalker", "time": 15.0})
        parent2.add_command({"type": "research_upgrade",
                            "upgrade": "GroundWeapons", "time": 25.0})

        child = self.village._crossover(parent1, parent2)
        self.assertIsInstance(child, GAChromosome)
        self.assertGreater(len(child.get_genes()), 0)

    def test_mutate(self):
        """Test mutation operation."""
        chromosome = GAChromosome()
        chromosome.add_command(
            {"type": "build_unit", "unit": "Zealot", "time": 10.0})
        chromosome.add_command(
            {"type": "build_building", "building": "Gateway", "time": 20.0})

        original_genes = chromosome.get_genes().copy()
        self.village._mutate(chromosome)

        # Mutation should change at least one gene
        mutated_genes = chromosome.get_genes()
        self.assertEqual(len(original_genes), len(mutated_genes))

    def test_check_stagnation_no_stagnation(self):
        """Test stagnation check when population is improving."""
        self.village.best_fitness = 0.5

        # Create a mock population with improving fitness
        self.village.population = GAPopulation(5)
        chromosome = GAChromosome()
        chromosome.set_fitness(0.8)  # Better than current best
        self.village.population.set_chromosome(0, chromosome)

        result = self.village._check_stagnation()
        self.assertFalse(result)
        self.assertEqual(self.village.stagnation_count, 0)

    def test_check_stagnation_with_stagnation(self):
        """Test stagnation check when population has stagnated."""
        self.village.best_fitness = 0.8
        self.village.stagnation_limit = 3
        self.village.stagnation_count = 3  # At the limit

        # Create a mock population with same fitness
        self.village.population = GAPopulation(5)
        chromosome = GAChromosome()
        chromosome.set_fitness(0.7)  # Worse than current best
        self.village.population.set_chromosome(0, chromosome)

        result = self.village._check_stagnation()
        self.assertTrue(result)

    def test_get_population_count(self):
        """Test getting population count."""
        # Mock population
        self.village.population = GAPopulation(10)
        for i in range(5):
            chromosome = GAChromosome()
            self.village.population.set_chromosome(i, chromosome)

        # Update stats to reflect the population
        self.village._update_stats()

        count = self.village.get_population_count()
        self.assertEqual(count, 5)

    def test_get_evolution(self):
        """Test getting evolution count."""
        self.village.evolution = 42
        self.assertEqual(self.village.get_evolution(), 42)

    def test_get_stagnation_count(self):
        """Test getting stagnation count."""
        self.village.stagnation_count = 7
        self.assertEqual(self.village.get_stagnation_count(), 7)

    def test_get_best_fitness(self):
        """Test getting best fitness."""
        self.village.best_fitness = 0.95
        self.assertEqual(self.village.get_best_fitness(), 0.95)

    def test_get_best_chromosome(self):
        """Test getting best chromosome."""
        chromosome = GAChromosome()
        chromosome.add_command(
            {"type": "build_unit", "unit": "Zealot", "time": 10.0})
        self.village.best_chromosome = chromosome

        result = self.village.get_best_chromosome()
        self.assertIsInstance(result, GAChromosome)
        self.assertEqual(len(result.get_genes()), 1)

    def test_get_best_chromosome_none(self):
        """Test getting best chromosome when none exists."""
        self.village.best_chromosome = None
        result = self.village.get_best_chromosome()
        self.assertIsNone(result)

    def test_get_stats(self):
        """Test getting comprehensive statistics."""
        # Set up some data
        self.village.evolution = 50
        self.village.stagnation_count = 3
        self.village.best_fitness = 0.75
        chromosome = GAChromosome()
        chromosome.add_command(
            {"type": "build_unit", "unit": "Zealot", "time": 10.0})
        self.village.best_chromosome = chromosome

        # Update the stats to reflect the current state
        self.village._update_stats()

        stats = self.village.get_stats()
        self.assertIsInstance(stats, VillageStats)
        self.assertEqual(stats.evolution, 50)
        self.assertEqual(stats.stagnation_count, 3)
        self.assertEqual(stats.best_fitness, 0.75)
        self.assertIsInstance(stats.best_chromosome, GAChromosome)

    def test_is_running(self):
        """Test checking if village is running."""
        self.assertFalse(self.village.is_running())
        self.village.running = True
        self.assertTrue(self.village.is_running())

    def test_get_stagnation_limit(self):
        """Test getting stagnation limit."""
        self.assertEqual(self.village.get_stagnation_limit(), 5)


class TestVillageManager(unittest.TestCase):
    """Test the VillageManager class."""

    def setUp(self):
        """Set up test fixtures."""
        self.config = GAConfiguration(
            population_size=20,
            generations=10,
            mutation_rate=0.1,
            crossover_rate=0.8
        )
        self.manager = VillageManager(self.config, stagnation_limit=10)

    def test_manager_initialization(self):
        """Test manager initialization."""
        self.assertEqual(self.manager.config, self.config)
        self.assertEqual(self.manager.stagnation_limit, 10)
        self.assertEqual(len(self.manager.villages), 0)
        self.assertFalse(self.manager.running)

    def test_add_village(self):
        """Test adding a village to the manager."""
        village = self.manager.add_village(
            population_limit=30,
            initial_population=15,
            recalc_elite_fitness=True
        )

        self.assertIsInstance(village, GAVillage)
        self.assertEqual(len(self.manager.villages), 1)
        self.assertEqual(village.population_limit, 30)
        self.assertEqual(village.initial_population, 15)
        self.assertTrue(village.recalc_elite_fitness)

    def test_add_multiple_villages(self):
        """Test adding multiple villages."""
        village1 = self.manager.add_village(20, 10)
        village2 = self.manager.add_village(25, 12)
        village3 = self.manager.add_village(30, 15)

        self.assertEqual(len(self.manager.villages), 3)
        self.assertEqual(self.manager.get_village_count(), 3)

    def test_get_total_population_count(self):
        """Test getting total population count across villages."""
        # Add villages with mock populations
        village1 = self.manager.add_village(20, 10)
        village2 = self.manager.add_village(25, 12)

        # Mock population counts
        village1.stats.population_count = 15
        village2.stats.population_count = 18

        total = self.manager.get_total_population_count()
        self.assertEqual(total, 33)

    def test_get_total_game_count(self):
        """Test getting total game count across villages."""
        # Add villages with mock game counts
        village1 = self.manager.add_village(20, 10)
        village2 = self.manager.add_village(25, 12)

        # Mock game counts
        village1.stats.game_count = 1000
        village2.stats.game_count = 1500

        total = self.manager.get_total_game_count()
        self.assertEqual(total, 2500)

    def test_get_best_fitness_across_villages(self):
        """Test getting best fitness across all villages."""
        # Add villages with different fitness values
        village1 = self.manager.add_village(20, 10)
        village2 = self.manager.add_village(25, 12)
        village3 = self.manager.add_village(30, 15)

        # Set different fitness values
        village1.best_fitness = 0.6
        village2.best_fitness = 0.8
        village3.best_fitness = 0.7

        best_fitness = self.manager.get_best_fitness_across_villages()
        self.assertEqual(best_fitness, 0.8)

    def test_get_best_chromosome_across_villages(self):
        """Test getting best chromosome across all villages."""
        # Add villages
        village1 = self.manager.add_village(20, 10)
        village2 = self.manager.add_village(25, 12)

        # Create chromosomes with different fitness
        chromosome1 = GAChromosome()
        chromosome1.add_command(
            {"type": "build_unit", "unit": "Zealot", "time": 10.0})
        chromosome1.set_fitness(0.6)

        chromosome2 = GAChromosome()
        chromosome2.add_command(
            {"type": "build_unit", "unit": "Stalker", "time": 15.0})
        chromosome2.set_fitness(0.8)

        village1.best_chromosome = chromosome1
        village2.best_chromosome = chromosome2

        best_chromosome = self.manager.get_best_chromosome_across_villages()
        self.assertEqual(best_chromosome.get_fitness(), 0.8)

    def test_get_village_stats(self):
        """Test getting statistics for all villages."""
        # Add villages
        village1 = self.manager.add_village(20, 10)
        village2 = self.manager.add_village(25, 12)

        # Set some stats
        village1.evolution = 50
        village1.best_fitness = 0.7
        village2.evolution = 75
        village2.best_fitness = 0.8

        stats_list = self.manager.get_village_stats()
        self.assertEqual(len(stats_list), 2)
        self.assertIsInstance(stats_list[0], VillageStats)
        self.assertIsInstance(stats_list[1], VillageStats)

    def test_start_stop_villages(self):
        """Test starting and stopping all villages."""
        # Add villages
        village1 = self.manager.add_village(20, 10)
        village2 = self.manager.add_village(25, 12)

        # Mock the start and stop methods
        village1.start = Mock()
        village2.start = Mock()
        village1.stop = Mock()
        village2.stop = Mock()

        # Test starting
        self.manager.start_all_villages()
        village1.start.assert_called_once()
        village2.start.assert_called_once()
        self.assertTrue(self.manager.running)

        # Test stopping
        self.manager.stop_all_villages()
        village1.stop.assert_called_once()
        village2.stop.assert_called_once()
        self.assertFalse(self.manager.running)


if __name__ == '__main__':
    unittest.main()
