"""
GAConfiguration class for genetic algorithm configuration.
"""

from dataclasses import dataclass


@dataclass
class GAConfiguration:
    """
    Configuration for genetic algorithm parameters.

    This corresponds to the C++ GAConfiguration class.
    """

    population_size: int = 100
    generations: int = 50
    mutation_rate: float = 0.1
    crossover_rate: float = 0.8
    elite_percentage: float = 0.1
    tournament_size: int = 3
    selection_method: str = "tournament"  # "tournament", "roulette", "rank"
    # For rank-based selection (1.0 = uniform, 2.0 = deterministic)
    selection_pressure: float = 1.5
    # "single_point", "two_point", "uniform", "order_based"
    crossover_method: str = "single_point"
    mutation_method: str = "random"  # "random", "swap", "insert", "inversion"

    def set_population_size(self, size: int):
        """Set the population size."""
        self.population_size = max(1, size)

    def set_generations(self, generations: int):
        """Set the number of generations."""
        self.generations = max(1, generations)

    def set_mutation_rate(self, rate: float):
        """Set the mutation rate."""
        self.mutation_rate = max(0.0, min(1.0, rate))

    def set_crossover_rate(self, rate: float):
        """Set the crossover rate."""
        self.crossover_rate = max(0.0, min(1.0, rate))

    def set_elite_percentage(self, percentage: float):
        """Set the elite percentage."""
        self.elite_percentage = max(0.0, min(1.0, percentage))

    def set_tournament_size(self, size: int):
        """Set the tournament size."""
        self.tournament_size = max(2, size)

    def set_selection_method(self, method: str):
        """Set the selection method."""
        valid_methods = ["tournament", "roulette", "rank"]
        if method in valid_methods:
            self.selection_method = method
        else:
            raise ValueError(
                f"Invalid selection method. Must be one of: {valid_methods}")

    def set_selection_pressure(self, pressure: float):
        """Set the selection pressure for rank-based selection."""
        self.selection_pressure = max(1.0, min(2.0, pressure))

    def set_crossover_method(self, method: str):
        """Set the crossover method."""
        valid_methods = ["single_point", "two_point", "uniform", "order_based"]
        if method in valid_methods:
            self.crossover_method = method
        else:
            raise ValueError(
                f"Invalid crossover method. Must be one of: {valid_methods}")

    def set_mutation_method(self, method: str):
        """Set the mutation method."""
        valid_methods = ["random", "swap", "insert", "inversion"]
        if method in valid_methods:
            self.mutation_method = method
        else:
            raise ValueError(
                f"Invalid mutation method. Must be one of: {valid_methods}")

    def get_elite_count(self) -> int:
        """Get the number of elite individuals."""
        return max(1, int(self.population_size * self.elite_percentage))

    def get_population_size(self) -> int:
        """Get the population size."""
        return self.population_size

    def get_generations(self) -> int:
        """Get the number of generations."""
        return self.generations

    def get_mutation_rate(self) -> float:
        """Get the mutation rate."""
        return self.mutation_rate

    def get_crossover_rate(self) -> float:
        """Get the crossover rate."""
        return self.crossover_rate

    def get_elite_percentage(self) -> float:
        """Get the elite percentage."""
        return self.elite_percentage

    def get_tournament_size(self) -> int:
        """Get the tournament size."""
        return self.tournament_size

    def get_selection_method(self) -> str:
        """Get the selection method."""
        return self.selection_method

    def get_selection_pressure(self) -> float:
        """Get the selection pressure."""
        return self.selection_pressure

    def get_crossover_method(self) -> str:
        """Get the crossover method."""
        return self.crossover_method

    def get_mutation_method(self) -> str:
        """Get the mutation method."""
        return self.mutation_method
