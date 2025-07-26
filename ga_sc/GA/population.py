"""
GAPopulation class for genetic algorithm populations.
"""

from typing import List, Optional
from dataclasses import dataclass, field

from .chromosome import GAChromosome


@dataclass
class GAPopulation:
    """
    Represents a population in the genetic algorithm.

    This corresponds to the C++ GAPopulation class.
    """

    size: int
    chromosomes: List[Optional[GAChromosome]] = field(default_factory=list)

    def __post_init__(self):
        """Initialize the population after creation."""
        self.chromosomes = [None] * self.size

    def get_chromosome(self, index: int) -> Optional[GAChromosome]:
        """Get a chromosome at the specified index."""
        if 0 <= index < self.size:
            return self.chromosomes[index]
        return None

    def set_chromosome(self, index: int, chromosome: GAChromosome):
        """Set a chromosome at the specified index."""
        if 0 <= index < self.size:
            self.chromosomes[index] = chromosome

    def get_size(self) -> int:
        """Get the population size."""
        return self.size

    def resize(self, new_size: int):
        """Resize the population."""
        if new_size > self.size:
            # Expand population
            self.chromosomes.extend([None] * (new_size - self.size))
        else:
            # Shrink population
            self.chromosomes = self.chromosomes[:new_size]

        self.size = new_size

    def sort_by_fitness(self):
        """Sort the population by fitness in descending order."""
        # Remove None values and sort
        valid_chromosomes = [c for c in self.chromosomes if c is not None]
        valid_chromosomes.sort(key=lambda c: c.get_fitness(), reverse=True)

        # Pad with None values if needed
        while len(valid_chromosomes) < self.size:
            valid_chromosomes.append(None)

        self.chromosomes = valid_chromosomes

    def get_best_chromosome(self) -> Optional[GAChromosome]:
        """Get the chromosome with the highest fitness."""
        best_chromosome = None
        best_fitness = float('-inf')

        for chromosome in self.chromosomes:
            if chromosome and chromosome.get_fitness() > best_fitness:
                best_fitness = chromosome.get_fitness()
                best_chromosome = chromosome

        return best_chromosome

    def get_worst_chromosome(self) -> Optional[GAChromosome]:
        """Get the chromosome with the lowest fitness."""
        worst_chromosome = None
        worst_fitness = float('inf')

        for chromosome in self.chromosomes:
            if chromosome and chromosome.get_fitness() < worst_fitness:
                worst_fitness = chromosome.get_fitness()
                worst_chromosome = chromosome

        return worst_chromosome

    def get_average_fitness(self) -> float:
        """Get the average fitness of the population."""
        valid_chromosomes = [c for c in self.chromosomes if c is not None]
        if not valid_chromosomes:
            return 0.0

        total_fitness = sum(c.get_fitness() for c in valid_chromosomes)
        return total_fitness / len(valid_chromosomes)

    def clear(self):
        """Clear all chromosomes."""
        self.chromosomes = [None] * self.size

    def is_empty(self) -> bool:
        """Check if the population is empty."""
        return all(c is None for c in self.chromosomes)

    def get_valid_count(self) -> int:
        """Get the number of valid chromosomes."""
        return sum(1 for c in self.chromosomes if c is not None)
