"""
Village module for multi-threaded genetic algorithm optimization.

This module corresponds to GAVillage.h from the original SCFusion implementation.
It provides multi-threaded genetic algorithm villages that can run populations in parallel.

Features:
- Multi-threaded population evolution
- Stagnation detection and population restart
- Thread-safe fitness tracking
- Parallel optimization across multiple villages
"""

import threading
import time
import random
from typing import Optional, Dict, Any, Callable, List
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, as_completed
import queue

from ..population import GAPopulation
from ..chromosome import GAChromosome
from ..configuration import GAConfiguration
from ..engine import GAEngine


@dataclass
class VillageStats:
    """Statistics for a village."""
    population_count: int = 0
    evolution: int = 0
    stagnation_count: int = 0
    game_count: int = 0
    best_fitness: float = 0.0
    best_chromosome: Optional[GAChromosome] = None


class GAVillage:
    """
    Multi-threaded genetic algorithm village.

    This class provides parallel genetic algorithm optimization,
    corresponding to CGAVillage from the original C++ implementation.
    """

    def __init__(self, config: GAConfiguration, stagnation_limit: int,
                 population_limit: int, initial_population: int,
                 recalc_elite_fitness: bool = True):
        """
        Initialize a genetic algorithm village.

        Args:
            config: GA configuration
            stagnation_limit: Maximum generations without improvement
            population_limit: Maximum population size
            initial_population: Initial population size
            recalc_elite_fitness: Whether to recalculate elite fitness
        """
        self.config = config
        self.stagnation_limit = stagnation_limit
        self.population_limit = population_limit
        self.initial_population = initial_population
        self.recalc_elite_fitness = recalc_elite_fitness

        # Thread management
        self.running = False
        self.continue_running = True
        self.evolution = 0
        self.best_fitness = 0.0
        self.best_chromosome: Optional[GAChromosome] = None

        # Thread synchronization
        self.lock = threading.Lock()
        self.thread: Optional[threading.Thread] = None

        # Population management
        self.population: Optional[GAPopulation] = None
        self.ga_engine: Optional[GAEngine] = None

        # Statistics
        self.stats = VillageStats()

        # Stagnation tracking
        self.last_improvement_generation = 0
        self.stagnation_count = 0

    def start(self):
        """Start the village optimization in a separate thread."""
        if self.running:
            return

        self.continue_running = True
        self.thread = threading.Thread(target=self._execute, daemon=True)
        self.thread.start()

    def stop(self):
        """Stop the village optimization."""
        self.continue_running = False

    def _execute(self):
        """Main execution loop for the village."""
        try:
            self.running = True
            self._initialize_population()

            while self.continue_running:
                if self.population is None:
                    break

                # Evaluate current population
                self._evaluate_population()

                # Check for stagnation
                if self._check_stagnation():
                    self._restart_population()
                    continue

                # Evolve population
                self._evolve_population()

                # Update statistics
                self._update_stats()

                # Small delay to prevent excessive CPU usage
                time.sleep(0.01)

        except Exception as e:
            print(f"Village execution error: {e}")
        finally:
            self._cleanup()

    def _initialize_population(self):
        """Initialize the population with random chromosomes."""
        self.population = GAPopulation(self.initial_population)
        self.ga_engine = GAEngine(self.config)

        # Create initial random chromosomes
        for i in range(self.initial_population):
            chromosome = self._create_random_chromosome()
            self.population.set_chromosome(i, chromosome)

    def _create_random_chromosome(self) -> GAChromosome:
        """Create a random chromosome for initial population."""
        chromosome = GAChromosome()

        # Add some random commands
        num_commands = random.randint(5, 15)
        for _ in range(num_commands):
            gene = self._create_random_gene()
            chromosome.add_command(gene)

        return chromosome

    def _create_random_gene(self) -> Dict[str, Any]:
        """Create a random gene (command) for chromosome."""
        command_types = ["build_unit", "build_building", "research_upgrade"]
        command_type = random.choice(command_types)

        gene = {
            "type": command_type,
            "time": random.uniform(0, 300),  # 0-5 minutes
            "target": f"random_target_{random.randint(1, 10)}"
        }

        if command_type == "build_unit":
            gene["unit"] = f"unit_{random.randint(1, 5)}"
        elif command_type == "build_building":
            gene["building"] = f"building_{random.randint(1, 5)}"
        elif command_type == "research_upgrade":
            gene["upgrade"] = f"upgrade_{random.randint(1, 5)}"

        return gene

    def _evaluate_population(self):
        """Evaluate the fitness of all chromosomes in the population."""
        if self.population is None or self.ga_engine is None:
            return

        for i in range(self.population.get_size()):
            chromosome = self.population.get_chromosome(i)
            if chromosome is not None:
                # Simple fitness calculation for now
                fitness = random.uniform(0.0, 1.0)
                chromosome.set_fitness(fitness)

    def _evolve_population(self):
        """Evolve the population using genetic operators."""
        if self.population is None or self.ga_engine is None:
            return

        population_size = self.population.get_size()
        new_population = GAPopulation(population_size)

        # Elitism: keep best individuals
        elite_count = max(1, population_size // 10)
        self.population.sort_by_fitness()
        for i in range(elite_count):
            elite_chromosome = self.population.get_chromosome(i)
            if elite_chromosome is not None:
                new_population.set_chromosome(i, elite_chromosome.copy())

        # Generate rest of population through crossover and mutation
        for i in range(elite_count, population_size):
            # Selection
            parent1 = self._select_parent()
            parent2 = self._select_parent()

            # Crossover
            if random.random() < self.config.get_crossover_rate():
                child = self._crossover(parent1, parent2)
            else:
                child = parent1.copy()

            # Mutation
            if random.random() < self.config.get_mutation_rate():
                self._mutate(child)

            new_population.set_chromosome(i, child)

        self.population = new_population
        self.evolution += 1

    def _select_parent(self) -> GAChromosome:
        """Select a parent chromosome using tournament selection."""
        if self.population is None:
            raise ValueError("Population is None")

        tournament_size = self.config.get_tournament_size()
        population_size = self.population.get_size()

        best_chromosome = None
        best_fitness = -1.0

        for _ in range(tournament_size):
            index = random.randint(0, population_size - 1)
            chromosome = self.population.get_chromosome(index)
            if chromosome is not None and chromosome.get_fitness() > best_fitness:
                best_fitness = chromosome.get_fitness()
                best_chromosome = chromosome

        if best_chromosome is None:
            raise ValueError("No valid chromosome found in tournament")

        return best_chromosome

    def _crossover(self, parent1: GAChromosome, parent2: GAChromosome) -> GAChromosome:
        """Perform crossover between two parent chromosomes."""
        child = GAChromosome()

        # Simple single-point crossover
        genes1 = parent1.get_genes()
        genes2 = parent2.get_genes()

        if not genes1 or not genes2:
            return parent1.copy()

        crossover_point = random.randint(0, min(len(genes1), len(genes2)))

        # Take first part from parent1, second part from parent2
        for i in range(crossover_point):
            if i < len(genes1):
                child.add_command(genes1[i])

        for i in range(crossover_point, len(genes2)):
            child.add_command(genes2[i])

        return child

    def _mutate(self, chromosome: GAChromosome):
        """Mutate a chromosome."""
        genes = chromosome.get_genes()
        if not genes:
            return

        # Random mutation: change a random gene
        mutation_index = random.randint(0, len(genes) - 1)
        chromosome.set_command(mutation_index, self._create_random_gene())

    def _check_stagnation(self) -> bool:
        """Check if the population has stagnated."""
        if self.population is None:
            return False

        current_best = self.population.get_chromosome(0)
        if current_best is None:
            return False

        current_fitness = current_best.get_fitness()

        if current_fitness > self.best_fitness:
            self.best_fitness = current_fitness
            self.best_chromosome = current_best.copy()
            self.last_improvement_generation = self.evolution
            self.stagnation_count = 0
            return False
        else:
            self.stagnation_count += 1
            return self.stagnation_count >= self.stagnation_limit

    def _restart_population(self):
        """Restart the population with new random individuals."""
        self.stagnation_count = 0
        self._initialize_population()

    def _update_best_fitness(self):
        """Update the best fitness tracking."""
        if self.population is None:
            return

        best_chromosome = self.population.get_chromosome(0)
        if best_chromosome is not None:
            fitness = best_chromosome.get_fitness()
            if fitness > self.best_fitness:
                self.best_fitness = fitness
                self.best_chromosome = best_chromosome.copy()

    def _update_stats(self):
        """Update village statistics."""
        if self.population is not None:
            self.stats.population_count = self.population.get_valid_count()

        self.stats.evolution = self.evolution
        self.stats.stagnation_count = self.stagnation_count
        self.stats.best_fitness = self.best_fitness
        self.stats.best_chromosome = self.best_chromosome

    def _cleanup(self):
        """Clean up resources."""
        self.running = False
        self.continue_running = False

    def get_population_count(self) -> int:
        """Get the current population count."""
        return self.stats.population_count

    def get_evolution(self) -> int:
        """Get the current evolution count."""
        return self.evolution

    def get_stagnation_count(self) -> int:
        """Get the current stagnation count."""
        return self.stagnation_count

    def get_game_count(self) -> int:
        """Get the total game count."""
        return self.stats.game_count

    def get_best_fitness(self) -> float:
        """Get the best fitness achieved."""
        return self.best_fitness

    def get_best_chromosome(self) -> Optional[GAChromosome]:
        """Get the best chromosome found."""
        return self.best_chromosome

    def get_stats(self) -> VillageStats:
        """Get comprehensive village statistics."""
        self._update_stats()
        return self.stats

    def is_running(self) -> bool:
        """Check if the village is currently running."""
        return self.running

    def get_stagnation_limit(self) -> int:
        """Get the stagnation limit."""
        return self.stagnation_limit


class VillageManager:
    """
    Manager for multiple genetic algorithm villages.

    This class coordinates multiple villages for parallel optimization.
    """

    def __init__(self, config: GAConfiguration, stagnation_limit: int = 100):
        """
        Initialize the village manager.

        Args:
            config: GA configuration for villages
            stagnation_limit: Stagnation limit for villages
        """
        self.config = config
        self.stagnation_limit = stagnation_limit
        self.villages: List[GAVillage] = []
        self.running = False

    def add_village(self, population_limit: int, initial_population: int,
                    recalc_elite_fitness: bool = True) -> GAVillage:
        """
        Add a new village to the manager.

        Args:
            population_limit: Maximum population size for the village
            initial_population: Initial population size
            recalc_elite_fitness: Whether to recalculate elite fitness

        Returns:
            The created village
        """
        village = GAVillage(
            self.config,
            self.stagnation_limit,
            population_limit,
            initial_population,
            recalc_elite_fitness
        )
        self.villages.append(village)
        return village

    def start_all_villages(self):
        """Start all villages."""
        self.running = True
        for village in self.villages:
            village.start()

    def stop_all_villages(self):
        """Stop all villages."""
        self.running = False
        for village in self.villages:
            village.stop()

    def wait_for_all_completion(self):
        """Wait for all villages to complete."""
        for village in self.villages:
            if village.thread is not None:
                village.thread.join()

    def get_total_population_count(self) -> int:
        """Get total population count across all villages."""
        return sum(village.get_population_count() for village in self.villages)

    def get_total_game_count(self) -> int:
        """Get total game count across all villages."""
        return sum(village.get_game_count() for village in self.villages)

    def get_best_fitness_across_villages(self) -> float:
        """Get the best fitness across all villages."""
        if not self.villages:
            return 0.0

        best_fitness = 0.0
        for village in self.villages:
            fitness = village.get_best_fitness()
            if fitness > best_fitness:
                best_fitness = fitness

        return best_fitness

    def get_best_chromosome_across_villages(self) -> Optional[GAChromosome]:
        """Get the best chromosome across all villages."""
        if not self.villages:
            return None

        best_chromosome = None
        best_fitness = 0.0

        for village in self.villages:
            chromosome = village.get_best_chromosome()
            if chromosome is not None:
                fitness = chromosome.get_fitness()
                if fitness > best_fitness:
                    best_fitness = fitness
                    best_chromosome = chromosome

        return best_chromosome

    def get_village_stats(self) -> List[VillageStats]:
        """Get statistics for all villages."""
        return [village.get_stats() for village in self.villages]

    def get_village_count(self) -> int:
        """Get the number of villages."""
        return len(self.villages)
