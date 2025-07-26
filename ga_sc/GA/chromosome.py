"""
GAChromosome class for genetic algorithm chromosomes.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import copy


@dataclass
class GAChromosome:
    """
    Represents a chromosome in the genetic algorithm.

    This corresponds to the C++ GAChromosome class.
    """

    genes: List[Dict[str, Any]] = field(default_factory=list)
    fitness: float = 0.0

    def add_command(self, command: Dict[str, Any]):
        """Add a command gene to the chromosome."""
        self.genes.append(command.copy())

    def remove_command(self, index: int):
        """Remove a command gene at the specified index."""
        if 0 <= index < len(self.genes):
            del self.genes[index]

    def get_command(self, index: int) -> Optional[Dict[str, Any]]:
        """Get a command gene at the specified index."""
        if 0 <= index < len(self.genes):
            return self.genes[index].copy()
        return None

    def set_command(self, index: int, command: Dict[str, Any]):
        """Set a command gene at the specified index."""
        if 0 <= index < len(self.genes):
            self.genes[index] = command.copy()

    def get_genes(self) -> List[Dict[str, Any]]:
        """Get all genes."""
        return [gene.copy() for gene in self.genes]

    def set_genes(self, genes: List[Dict[str, Any]]):
        """Set all genes."""
        self.genes = [gene.copy() for gene in genes]

    def get_fitness(self) -> float:
        """Get the fitness value."""
        return self.fitness

    def set_fitness(self, fitness: float):
        """Set the fitness value."""
        self.fitness = fitness

    def get_length(self) -> int:
        """Get the number of genes."""
        return len(self.genes)

    def is_empty(self) -> bool:
        """Check if the chromosome is empty."""
        return len(self.genes) == 0

    def clear(self):
        """Clear all genes."""
        self.genes.clear()
        self.fitness = 0.0

    def copy(self) -> 'GAChromosome':
        """Create a deep copy of this chromosome."""
        return GAChromosome(
            genes=[gene.copy() for gene in self.genes],
            fitness=self.fitness
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "genes": [gene.copy() for gene in self.genes],
            "fitness": self.fitness
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'GAChromosome':
        """Create from dictionary."""
        return cls(
            genes=[gene.copy() for gene in data.get("genes", [])],
            fitness=data.get("fitness", 0.0)
        )
