"""
Unit tests for genetic algorithm engine components.
"""

from ga_sc.SC2.race_types import RaceType
from ga_sc.SC2.version import SC2Version
from ga_sc.SC2.engine import SC2Engine
from ga_sc.GA.configuration import GAConfiguration
from ga_sc.GA.population import GAPopulation
from ga_sc.GA.chromosome import GAChromosome
from ga_sc.GA.engine import GAEngine
import unittest
from unittest.mock import Mock, patch
import sys
import os

# Add the parent directory to the path to import the modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class TestGAEngine(unittest.TestCase):
    """Test cases for GAEngine class."""

    def setUp(self):
        """Set up test fixtures."""
        self.version = SC2Version("Wings of Liberty", "1.0.0")
        self.sc2_engine = SC2Engine(self.version)
        self.ga_engine = GAEngine(self.sc2_engine)

    def test_initialization(self):
        """Test GAEngine initialization."""
        self.assertIsNotNone(self.ga_engine)
        self.assertEqual(self.ga_engine.current_generation, 0)
        self.assertEqual(self.ga_engine.best_fitness, 0.0)
        self.assertIsNone(self.ga_engine.best_chromosome)

    def test_set_population_size(self):
        """Test setting population size."""
        self.ga_engine.set_population_size(200)
        self.assertEqual(self.ga_engine.configuration.population_size, 200)

    def test_set_generations(self):
        """Test setting number of generations."""
        self.ga_engine.set_generations(100)
        self.assertEqual(self.ga_engine.configuration.generations, 100)

    def test_set_mutation_rate(self):
        """Test setting mutation rate."""
        self.ga_engine.set_mutation_rate(0.2)
        self.assertEqual(self.ga_engine.configuration.mutation_rate, 0.2)

    def test_set_crossover_rate(self):
        """Test setting crossover rate."""
        self.ga_engine.set_crossover_rate(0.9)
        self.assertEqual(self.ga_engine.configuration.crossover_rate, 0.9)

    def test_set_race(self):
        """Test setting race type."""
        self.ga_engine.set_race(RaceType.TERRAN)
        self.assertEqual(self.ga_engine.race_type, RaceType.TERRAN)

    def test_configure_from_settings(self):
        """Test configuring from settings data."""
        settings_data = {
            "ga_basic": {
                "population_size": 150,
                "generations": 75,
                "mutation_rate": 0.15,
                "crossover_rate": 0.85
            },
            "ga_advanced": {
                "elite_size": 0.15,
                "selection_pressure": 1.7,
                "selection_method": "tournament",
                "crossover_method": "two_point",
                "mutation_method": "swap",
                "tournament_size": 4
            },
            "constraints": {
                "max_apm_constraint": 250,
                "enable_resource_constraints": True,
                "mineral_limit": 1500,
                "gas_limit": 800,
                "enforce_tech_tree_requirements": True
            }
        }

        self.ga_engine.configure_from_settings(settings_data)

        # Check basic settings
        self.assertEqual(self.ga_engine.configuration.population_size, 150)
        self.assertEqual(self.ga_engine.configuration.generations, 75)
        self.assertEqual(self.ga_engine.configuration.mutation_rate, 0.15)
        self.assertEqual(self.ga_engine.configuration.crossover_rate, 0.85)

        # Check advanced settings
        self.assertEqual(self.ga_engine.configuration.elite_percentage, 0.15)
        self.assertEqual(self.ga_engine.configuration.selection_pressure, 1.7)
        self.assertEqual(
            self.ga_engine.configuration.selection_method, "tournament")
        self.assertEqual(
            self.ga_engine.configuration.crossover_method, "two_point")
        self.assertEqual(self.ga_engine.configuration.mutation_method, "swap")
        self.assertEqual(self.ga_engine.configuration.tournament_size, 4)

        # Check constraints
        self.assertEqual(self.ga_engine.constraints["max_apm_constraint"], 250)

    def test_optimize_memory_usage(self):
        """Test memory optimization."""
        # Create a population with some low-fitness chromosomes
        self.ga_engine.initialize_population()

        # Set some chromosomes to low fitness
        for i in range(5):
            chromosome = self.ga_engine.population.get_chromosome(i)
            chromosome.set_fitness(0.005)  # Very low fitness

        # Run memory optimization
        self.ga_engine.optimize_memory_usage()

        # Check that low-fitness chromosomes have been optimized
        for i in range(5):
            chromosome = self.ga_engine.population.get_chromosome(i)
            genes = chromosome.get_genes()
            self.assertLessEqual(len(genes), 20)

    def test_get_race_specific_stats(self):
        """Test getting race-specific statistics."""
        self.ga_engine.set_race(RaceType.PROTOSS)
        stats = self.ga_engine.get_race_specific_stats()

        self.assertEqual(stats["race_type"], "Protoss")
        self.assertIn("mutation_rate", stats)
        self.assertIn("crossover_rate", stats)
        self.assertIn("selection_pressure", stats)
        self.assertIn("preferred_units", stats)
        self.assertIn("preferred_buildings", stats)
        self.assertIn("tech_path_weights", stats)


class TestGAChromosome(unittest.TestCase):
    """Test cases for GAChromosome class."""

    def setUp(self):
        """Set up test fixtures."""
        self.chromosome = GAChromosome()

    def test_initialization(self):
        """Test chromosome initialization."""
        self.assertIsNotNone(self.chromosome)
        self.assertEqual(self.chromosome.get_fitness(), 0.0)
        self.assertEqual(len(self.chromosome.get_genes()), 0)

    def test_add_command(self):
        """Test adding commands to chromosome."""
        command = {"type": "build_unit", "unit": "Zealot", "time": 10.0}
        self.chromosome.add_command(command)

        genes = self.chromosome.get_genes()
        self.assertEqual(len(genes), 1)
        self.assertEqual(genes[0]["type"], "build_unit")
        self.assertEqual(genes[0]["unit"], "Zealot")

    def test_set_fitness(self):
        """Test setting fitness value."""
        self.chromosome.set_fitness(0.85)
        self.assertEqual(self.chromosome.get_fitness(), 0.85)

    def test_copy(self):
        """Test chromosome copying."""
        command = {"type": "build_unit", "unit": "Stalker", "time": 15.0}
        self.chromosome.add_command(command)
        self.chromosome.set_fitness(0.75)

        copy = self.chromosome.copy()

        self.assertIsNot(copy, self.chromosome)
        self.assertEqual(copy.get_fitness(), self.chromosome.get_fitness())
        self.assertEqual(len(copy.get_genes()),
                         len(self.chromosome.get_genes()))

    def test_to_dict(self):
        """Test chromosome serialization."""
        command = {"type": "build_building",
                   "building": "Gateway", "time": 5.0}
        self.chromosome.add_command(command)
        self.chromosome.set_fitness(0.6)

        data = self.chromosome.to_dict()

        self.assertIn("genes", data)
        self.assertIn("fitness", data)
        self.assertEqual(data["fitness"], 0.6)
        self.assertEqual(len(data["genes"]), 1)

    def test_from_dict(self):
        """Test chromosome deserialization."""
        data = {
            "genes": [{"type": "build_unit", "unit": "Adept", "time": 20.0}],
            "fitness": 0.8
        }

        chromosome = GAChromosome.from_dict(data)

        self.assertEqual(chromosome.get_fitness(), 0.8)
        genes = chromosome.get_genes()
        self.assertEqual(len(genes), 1)
        self.assertEqual(genes[0]["type"], "build_unit")


class TestGAPopulation(unittest.TestCase):
    """Test cases for GAPopulation class."""

    def setUp(self):
        """Set up test fixtures."""
        self.population = GAPopulation(100)

    def test_initialization(self):
        """Test population initialization."""
        self.assertIsNotNone(self.population)
        self.assertEqual(self.population.get_size(), 100)

    def test_set_get_chromosome(self):
        """Test setting and getting chromosomes."""
        chromosome = GAChromosome()
        chromosome.set_fitness(0.7)

        self.population.set_chromosome(0, chromosome)
        retrieved = self.population.get_chromosome(0)

        self.assertEqual(retrieved.get_fitness(), 0.7)

    def test_resize(self):
        """Test population resizing."""
        self.population.resize(50)
        self.assertEqual(self.population.get_size(), 50)

    def test_sort_by_fitness(self):
        """Test population sorting by fitness."""
        # Create chromosomes with different fitness values
        for i in range(5):
            chromosome = GAChromosome()
            chromosome.set_fitness(0.1 * (i + 1))  # 0.1, 0.2, 0.3, 0.4, 0.5
            self.population.set_chromosome(i, chromosome)

        self.population.sort_by_fitness()

        # Check that chromosomes are sorted in descending order
        for i in range(4):
            current = self.population.get_chromosome(i)
            next_chrom = self.population.get_chromosome(i + 1)
            self.assertGreaterEqual(
                current.get_fitness(), next_chrom.get_fitness())


class TestGAConfiguration(unittest.TestCase):
    """Test cases for GAConfiguration class."""

    def setUp(self):
        """Set up test fixtures."""
        self.config = GAConfiguration()

    def test_initialization(self):
        """Test configuration initialization."""
        self.assertEqual(self.config.population_size, 100)
        self.assertEqual(self.config.generations, 50)
        self.assertEqual(self.config.mutation_rate, 0.1)
        self.assertEqual(self.config.crossover_rate, 0.8)
        self.assertEqual(self.config.elite_percentage, 0.1)
        self.assertEqual(self.config.tournament_size, 3)
        self.assertEqual(self.config.selection_method, "tournament")
        self.assertEqual(self.config.selection_pressure, 1.5)
        self.assertEqual(self.config.crossover_method, "single_point")
        self.assertEqual(self.config.mutation_method, "random")

    def test_set_population_size(self):
        """Test setting population size."""
        self.config.set_population_size(200)
        self.assertEqual(self.config.population_size, 200)

    def test_set_generations(self):
        """Test setting generations."""
        self.config.set_generations(100)
        self.assertEqual(self.config.generations, 100)

    def test_set_mutation_rate(self):
        """Test setting mutation rate."""
        self.config.set_mutation_rate(0.2)
        self.assertEqual(self.config.mutation_rate, 0.2)

    def test_set_crossover_rate(self):
        """Test setting crossover rate."""
        self.config.set_crossover_rate(0.9)
        self.assertEqual(self.config.crossover_rate, 0.9)

    def test_set_elite_percentage(self):
        """Test setting elite percentage."""
        self.config.set_elite_percentage(0.15)
        self.assertEqual(self.config.elite_percentage, 0.15)

    def test_set_tournament_size(self):
        """Test setting tournament size."""
        self.config.set_tournament_size(5)
        self.assertEqual(self.config.tournament_size, 5)

    def test_set_selection_method(self):
        """Test setting selection method."""
        self.config.set_selection_method("roulette")
        self.assertEqual(self.config.selection_method, "roulette")

    def test_set_selection_pressure(self):
        """Test setting selection pressure."""
        self.config.set_selection_pressure(1.8)
        self.assertEqual(self.config.selection_pressure, 1.8)

    def test_set_crossover_method(self):
        """Test setting crossover method."""
        self.config.set_crossover_method("two_point")
        self.assertEqual(self.config.crossover_method, "two_point")

    def test_set_mutation_method(self):
        """Test setting mutation method."""
        self.config.set_mutation_method("swap")
        self.assertEqual(self.config.mutation_method, "swap")

    def test_get_elite_count(self):
        """Test getting elite count."""
        self.config.population_size = 100
        self.config.elite_percentage = 0.1
        self.assertEqual(self.config.get_elite_count(), 10)

    def test_invalid_selection_method(self):
        """Test invalid selection method raises error."""
        with self.assertRaises(ValueError):
            self.config.set_selection_method("invalid")

    def test_invalid_crossover_method(self):
        """Test invalid crossover method raises error."""
        with self.assertRaises(ValueError):
            self.config.set_crossover_method("invalid")

    def test_invalid_mutation_method(self):
        """Test invalid mutation method raises error."""
        with self.assertRaises(ValueError):
            self.config.set_mutation_method("invalid")


if __name__ == '__main__':
    unittest.main()
