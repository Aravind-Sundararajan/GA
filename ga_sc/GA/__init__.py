"""
GA package for genetic algorithm optimization.
"""

from .engine import GAEngine
from .population import GAPopulation
from .chromosome import GAChromosome
from .configuration import GAConfiguration

# Planned features - these modules correspond to the original SCFusion implementation
# but are not yet fully implemented
try:
    from .Village import GAVillage
    from .NN import GANNChromosome, GANNChromosomeMutator
    from .calc import AbstractFitnessCalculator, StringFitnessCalculator, SequenceFitnessCalculator
except ImportError:
    # These modules are planned features and may not be fully implemented yet
    pass

__all__ = [
    # Core GA components (implemented)
    "GAEngine",
    "GAPopulation",
    "GAChromosome",
    "GAConfiguration",

    # Planned features (from original SCFusion)
    # "GAVillage",                    # Multi-threaded GA villages
    # "GANNChromosome",              # Neural network chromosomes
    # "GANNChromosomeMutator",       # Neural network mutators
    # "AbstractFitnessCalculator",   # Abstract fitness calculation
    # "StringFitnessCalculator",     # String-based fitness
    # "SequenceFitnessCalculator",   # Sequence-based fitness
]
