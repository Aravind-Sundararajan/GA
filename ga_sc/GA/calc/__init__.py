"""
Fitness calculation module for genetic algorithm optimization.

This module provides abstract fitness calculation classes for different types of optimization problems.
"""

from .fitness_calculator import AbstractFitnessCalculator, StringFitnessCalculator, SequenceFitnessCalculator

__all__ = ['AbstractFitnessCalculator', 'StringFitnessCalculator', 'SequenceFitnessCalculator']
