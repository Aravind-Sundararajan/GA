"""
GAEngine class for genetic algorithm optimization.
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
import random
import time
import concurrent.futures
from multiprocessing import Pool, cpu_count

from .population import GAPopulation
from .chromosome import GAChromosome
from .configuration import GAConfiguration
from ..SC2.engine import SC2Engine
from ..SC2.command import SC2Command, CommandType
from ..SC2.race_manager import race_manager
from ..SC2.race_types import RaceType


@dataclass
class GAEngine:
    """
    Genetic algorithm engine for build order optimization.

    This corresponds to the C++ GAEngine class and handles the genetic
    algorithm optimization process.
    """

    sc2_engine: SC2Engine
    configuration: GAConfiguration = field(default_factory=GAConfiguration)
    population: Optional[GAPopulation] = None
    current_generation: int = 0
    best_fitness: float = 0.0
    best_chromosome: Optional[GAChromosome] = None
    race_type: RaceType = RaceType.PROTOSS
    race_specific_config: Dict[str, Any] = field(default_factory=dict)
    constraints: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Initialize the engine after creation."""
        self.population = GAPopulation(self.configuration.population_size)
        self._initialize_race_specific_config()

    def _initialize_race_specific_config(self):
        """Initialize race-specific configuration."""
        race = race_manager.get_race(self.race_type)

        # Race-specific genetic algorithm parameters
        self.race_specific_config = {
            "Protoss": {
                "mutation_rate": 0.15,  # Higher mutation for tech-heavy race
                "crossover_rate": 0.8,  # High crossover for complex builds
                "selection_pressure": 1.8,  # Higher selection pressure
                "elite_size": 0.15,  # Larger elite for stable builds
                "preferred_units": ["Zealot", "Stalker", "Adept", "Sentry"],
                "preferred_buildings": ["Gateway", "CyberneticsCore", "RoboticsFacility"],
                "tech_path_weights": {
                    "Gateway": 1.0,
                    "CyberneticsCore": 0.9,
                    "RoboticsFacility": 0.8,
                    "Stargate": 0.7
                }
            },
            "Terran": {
                "mutation_rate": 0.12,  # Moderate mutation
                "crossover_rate": 0.75,  # Balanced crossover
                "selection_pressure": 1.6,  # Moderate selection pressure
                "elite_size": 0.12,  # Standard elite size
                "preferred_units": ["Marine", "Marauder", "SiegeTank", "Medivac"],
                "preferred_buildings": ["Barracks", "Factory", "Starport"],
                "tech_path_weights": {
                    "Barracks": 1.0,
                    "Factory": 0.9,
                    "Starport": 0.8
                }
            },
            "Zerg": {
                "mutation_rate": 0.18,  # Higher mutation for swarm strategies
                "crossover_rate": 0.85,  # Very high crossover for diverse builds
                "selection_pressure": 1.4,  # Lower selection pressure for diversity
                "elite_size": 0.10,  # Smaller elite for more exploration
                "preferred_units": ["Zergling", "Roach", "Hydralisk", "Mutalisk"],
                "preferred_buildings": ["SpawningPool", "RoachWarren", "HydraliskDen"],
                "tech_path_weights": {
                    "SpawningPool": 1.0,
                    "RoachWarren": 0.9,
                    "HydraliskDen": 0.8,
                    "Spire": 0.7
                }
            }
        }

    def set_race(self, race_type: RaceType):
        """Set the race type and update configuration accordingly."""
        self.race_type = race_type
        self._initialize_race_specific_config()
        self._apply_race_specific_config()

    def _apply_race_specific_config(self):
        """Apply race-specific configuration to the GA."""
        race_config = self.race_specific_config.get(self.race_type.value, {})

        # Apply race-specific parameters
        if "mutation_rate" in race_config:
            self.configuration.mutation_rate = race_config["mutation_rate"]
        if "crossover_rate" in race_config:
            self.configuration.crossover_rate = race_config["crossover_rate"]
        if "selection_pressure" in race_config:
            self.configuration.selection_pressure = race_config["selection_pressure"]

    def set_population_size(self, size: int):
        """Set the population size."""
        self.configuration.population_size = size
        if self.population:
            self.population.resize(size)

    def set_generations(self, generations: int):
        """Set the number of generations."""
        self.configuration.generations = generations

    def set_mutation_rate(self, rate: float):
        """Set the mutation rate."""
        self.configuration.mutation_rate = rate

    def set_crossover_rate(self, rate: float):
        """Set the crossover rate."""
        self.configuration.crossover_rate = rate

    def set_target(self, target_data: Dict[str, Any]):
        """Set the optimization target."""
        self.sc2_engine.set_target(target_data)

    def configure_from_settings(self, settings_data: Dict[str, Any]):
        """
        Configure the GA engine from settings data.

        Args:
            settings_data (Dict[str, Any]): Settings data containing:
                - ga_basic: Basic GA parameters (population_size, generations, mutation_rate, crossover_rate)
                - ga_advanced: Advanced GA parameters (elite_size, selection_pressure, selection_method, etc.)
                - constraints: Build order constraints
        """
        # Configure basic GA settings
        ga_basic = settings_data.get("ga_basic", {})
        if "population_size" in ga_basic:
            self.set_population_size(ga_basic["population_size"])
        if "generations" in ga_basic:
            self.set_generations(ga_basic["generations"])
        if "mutation_rate" in ga_basic:
            self.set_mutation_rate(ga_basic["mutation_rate"])
        if "crossover_rate" in ga_basic:
            self.set_crossover_rate(ga_basic["crossover_rate"])

        # Configure advanced GA settings
        ga_advanced = settings_data.get("ga_advanced", {})
        if "elite_size" in ga_advanced:
            self.configuration.elite_percentage = ga_advanced["elite_size"]
        if "selection_pressure" in ga_advanced:
            self.configuration.selection_pressure = ga_advanced["selection_pressure"]
        if "selection_method" in ga_advanced:
            self.configuration.selection_method = ga_advanced["selection_method"]
        if "crossover_method" in ga_advanced:
            self.configuration.crossover_method = ga_advanced["crossover_method"]
        if "mutation_method" in ga_advanced:
            self.configuration.mutation_method = ga_advanced["mutation_method"]
        if "tournament_size" in ga_advanced:
            self.configuration.tournament_size = ga_advanced["tournament_size"]

        # Store constraints for use in fitness evaluation
        self.constraints = settings_data.get("constraints", {})

    def optimize_memory_usage(self):
        """Optimize memory usage by cleaning up unused data and compressing chromosomes."""
        if not self.population:
            return

        # Clean up chromosomes with very low fitness
        for i in range(self.configuration.population_size):
            chromosome = self.population.get_chromosome(i)
            if chromosome and chromosome.get_fitness() < 0.01:
                # Remove unnecessary genes to save memory
                genes = chromosome.get_genes()
                if len(genes) > 20:  # Keep only the first 20 genes for low-fitness chromosomes
                    chromosome.set_genes(genes[:20])

        # Force garbage collection
        import gc
        gc.collect()

    def initialize_population(self):
        """Initialize the population with race-aware random chromosomes."""
        if not self.population:
            return

        for i in range(self.configuration.population_size):
            chromosome = self._create_race_aware_chromosome()
            self.population.set_chromosome(i, chromosome)

    def _create_race_aware_chromosome(self) -> GAChromosome:
        """Create a random chromosome with race-specific considerations."""
        chromosome = GAChromosome()
        race_config = self.race_specific_config.get(self.race_type.value, {})

        # Get race-specific preferred units and buildings
        preferred_units = race_config.get("preferred_units", [])
        preferred_buildings = race_config.get("preferred_buildings", [])

        # Create race-aware commands with validation
        # Reduced command count for better quality
        num_commands = random.randint(15, 40)
        commands_created = 0
        max_attempts = num_commands * 3  # Allow some retries for valid commands

        for attempt in range(max_attempts):
            if commands_created >= num_commands:
                break

            command = self._create_race_aware_command(
                preferred_units, preferred_buildings)

            # Try to validate the command (optional for initial population)
            if random.random() < 0.3:  # 30% chance to validate
                if self._validate_command(command):
                    chromosome.add_command(command)
                    commands_created += 1
            else:
                # Add command without validation (allows exploration)
                chromosome.add_command(command)
                commands_created += 1

        return chromosome

    def _create_race_aware_command(self, preferred_units: List[str], preferred_buildings: List[str]) -> Dict[str, Any]:
        """Create a random command with race-specific preferences."""
        # Weight command types to favor buildings early, then units, then upgrades
        command_weights = {
            "build_building": 0.5,  # 50% chance for buildings (prerequisites)
            "build_unit": 0.35,     # 35% chance for units
            "research_upgrade": 0.15  # 15% chance for upgrades
        }

        command_type = random.choices(
            list(command_weights.keys()),
            weights=list(command_weights.values())
        )[0]

        race = race_manager.get_race(self.race_type)
        race_config = self.race_specific_config.get(self.race_type.value, {})

        if command_type == "build_unit":
            # Prioritize target units if available
            target_units = self._get_target_units()
            if target_units and random.random() < 0.4:  # 40% chance to prioritize target units
                unit = random.choice(target_units)
            elif preferred_units and random.random() < 0.7:  # 70% chance to use preferred units
                unit = random.choice(preferred_units)
            else:
                # Fall back to all available units
                all_units = list(race.get_units().keys())
                unit = random.choice(all_units) if all_units else "Probe"

            return {
                "type": command_type,
                "unit": unit,
                "time": random.uniform(0, 300)
            }
        elif command_type == "build_building":
            # Prioritize target building prerequisites and upgrade prerequisites
            target_buildings = self._get_target_building_prerequisites()
            upgrade_buildings = self._get_upgrade_prerequisites()
            all_priority_buildings = target_buildings + upgrade_buildings

            # 40% chance to prioritize target/upgrade buildings
            if all_priority_buildings and random.random() < 0.4:
                building = random.choice(all_priority_buildings)
            elif preferred_buildings and random.random() < 0.8:  # 80% chance to use preferred buildings
                building = random.choice(preferred_buildings)
            else:
                # Fall back to all available buildings
                all_buildings = list(race.get_buildings().keys())
                building = random.choice(
                    all_buildings) if all_buildings else "Pylon"

            return {
                "type": command_type,
                "building": building,
                "time": random.uniform(0, 300)
            }
        else:  # research_upgrade
            # Use race-specific upgrades with validation
            valid_upgrades = self._get_valid_upgrades_for_race()
            if valid_upgrades:
                upgrade = random.choice(valid_upgrades)
            else:
                # Fallback to basic upgrades that are more likely to be valid
                upgrade = "GroundWeapons1" if self.race_type == RaceType.PROTOSS else "GroundWeapons1"

            return {
                "type": command_type,
                "upgrade": upgrade,
                "time": random.uniform(0, 300)
            }

    def _get_target_units(self) -> List[str]:
        """Get target units from the SC2 engine target."""
        if not self.sc2_engine.target:
            return []

        target_units = []
        for unit_name, count in self.sc2_engine.target.units.items():
            if count > 0:
                target_units.append(unit_name)

        return target_units

    def _get_target_building_prerequisites(self) -> List[str]:
        """Get building prerequisites needed for target units."""
        target_units = self._get_target_units()
        prerequisites = []

        # Add common prerequisites for target units
        for unit in target_units:
            if unit == "DarkTemplar":
                prerequisites.extend(
                    ["Gateway", "CyberneticsCore", "DarkShrine"])
            elif unit == "Zealot":
                prerequisites.extend(["Gateway"])
            elif unit == "Stalker":
                prerequisites.extend(["Gateway", "CyberneticsCore"])
            elif unit == "Adept":
                prerequisites.extend(["Gateway", "CyberneticsCore"])
            elif unit == "Sentry":
                prerequisites.extend(["Gateway", "CyberneticsCore"])
            elif unit == "Marine":
                prerequisites.extend(["Barracks"])
            elif unit == "Marauder":
                prerequisites.extend(["Barracks", "TechLab"])
            elif unit == "Zergling":
                prerequisites.extend(["SpawningPool"])
            elif unit == "Roach":
                prerequisites.extend(["SpawningPool", "RoachWarren"])

        # Add gas-producing buildings if target units require gas
        gas_units = ["DarkTemplar", "Stalker",
                     "Adept", "Sentry", "Marauder", "Roach"]
        if any(unit in target_units for unit in gas_units):
            if self.race_type == RaceType.PROTOSS:
                prerequisites.append("Assimilator")
            elif self.race_type == RaceType.TERRAN:
                prerequisites.append("Refinery")
            elif self.race_type == RaceType.ZERG:
                prerequisites.append("Extractor")

        return list(set(prerequisites))  # Remove duplicates

    def _get_upgrade_prerequisites(self) -> List[str]:
        """Get building prerequisites needed for upgrades."""
        prerequisites = []

        # Add common upgrade prerequisites
        if self.race_type == RaceType.PROTOSS:
            prerequisites.extend(
                ["Forge", "CyberneticsCore", "TwilightCouncil"])
        elif self.race_type == RaceType.TERRAN:
            prerequisites.extend(["EngineeringBay", "Armory", "TechLab"])
        elif self.race_type == RaceType.ZERG:
            prerequisites.extend(
                ["EvolutionChamber", "Spire", "UltraliskCavern"])

        return prerequisites

    def _get_valid_upgrades_for_race(self) -> List[str]:
        """Get valid upgrades for the current race."""
        if self.race_type == RaceType.PROTOSS:
            return ["GroundWeapons1", "GroundArmor1", "Shields1"]
        elif self.race_type == RaceType.TERRAN:
            return ["GroundWeapons1", "GroundArmor1", "Stimpack"]
        elif self.race_type == RaceType.ZERG:
            return ["MeleeWeapons1", "GroundArmor1", "MetabolicBoost"]
        else:
            return ["GroundWeapons1", "GroundArmor1"]

    def _validate_command(self, command: Dict[str, Any]) -> bool:
        """Validate if a command can be executed given the current state."""
        try:
            # Create a temporary state to test the command
            temp_state = self.sc2_engine.current_state.copy(
            ) if self.sc2_engine.current_state else None
            if not temp_state:
                return False

            # Create SC2Command from the gene
            if command["type"] == "build_unit":
                sc2_command = SC2Command(
                    command_type=CommandType.BUILD_UNIT,
                    time=command["time"],
                    data={"unit_name": command["unit"]}
                )
            elif command["type"] == "build_building":
                sc2_command = SC2Command(
                    command_type=CommandType.BUILD_BUILDING,
                    time=command["time"],
                    data={"building_name": command["building"]}
                )
            elif command["type"] == "research_upgrade":
                sc2_command = SC2Command(
                    command_type=CommandType.RESEARCH_UPGRADE,
                    time=command["time"],
                    data={"upgrade_name": command["upgrade"]}
                )
            else:
                return False

            # Test if the command can be executed
            return sc2_command.execute(temp_state)

        except Exception:
            return False

    def _create_random_chromosome(self) -> GAChromosome:
        """Create a random chromosome (legacy method)."""
        return self._create_race_aware_chromosome()

    def _create_random_command(self) -> Dict[str, Any]:
        """Create a random command (legacy method)."""
        race = race_manager.get_race(self.race_type)
        preferred_units = list(race.get_units().keys())[:5]  # First 5 units
        preferred_buildings = list(race.get_buildings().keys())[
            :5]  # First 5 buildings
        return self._create_race_aware_command(preferred_units, preferred_buildings)

    def evaluate_fitness(self, chromosome: GAChromosome) -> float:
        """Evaluate the fitness of a chromosome with race-specific considerations."""
        try:
            # Clear previous commands
            self.sc2_engine.clear_commands()

            # Convert chromosome to commands
            commands = self._chromosome_to_commands(chromosome)

            # Add commands to engine
            for command in commands:
                self.sc2_engine.add_command(command)

            # Execute commands and get results
            results = self.sc2_engine.execute_commands()
            base_fitness = results.get("fitness", 0.0)

            # Apply race-specific fitness modifiers
            race_fitness = self._apply_race_specific_fitness(
                base_fitness, chromosome, results)

            return race_fitness

        except Exception as e:
            print(f"Error evaluating fitness: {e}")
            return 0.0

    def _apply_race_specific_fitness(self, base_fitness: float, chromosome: GAChromosome, results: Dict[str, Any] = None) -> float:
        """Apply race-specific fitness modifiers."""
        race_config = self.race_specific_config.get(self.race_type.value, {})
        race = race_manager.get_race(self.race_type)

        # Get chromosome genes
        genes = chromosome.get_genes()

        # Calculate race-specific bonuses
        tech_path_bonus = self._calculate_tech_path_bonus(genes, race_config)
        unit_composition_bonus = self._calculate_unit_composition_bonus(
            genes, race)
        build_order_smoothness = self._calculate_build_order_smoothness(
            genes, race)

        # Apply bonuses
        modified_fitness = base_fitness
        modified_fitness += tech_path_bonus * 0.1  # 10% weight
        modified_fitness += unit_composition_bonus * 0.15  # 15% weight
        modified_fitness += build_order_smoothness * 0.05  # 5% weight

        # Additional penalty for failed commands in race-specific context
        if results and results.get("failed_commands", 0) > 0:
            # Penalty for invalid race-specific commands
            race_penalty = results.get(
                "failed_commands", 0) * 10  # Reduced penalty
            modified_fitness = max(0.0, modified_fitness - race_penalty)

        return max(0.0, modified_fitness)

    def _calculate_tech_path_bonus(self, genes: List[Dict[str, Any]], race_config: Dict[str, Any]) -> float:
        """Calculate bonus for following race-specific tech paths."""
        tech_path_weights = race_config.get("tech_path_weights", {})
        bonus = 0.0

        for gene in genes:
            if gene["type"] == "build_building":
                building = gene["building"]
                weight = tech_path_weights.get(building, 0.5)
                bonus += weight

        return bonus / max(len(genes), 1)

    def _calculate_unit_composition_bonus(self, genes: List[Dict[str, Any]], race) -> float:
        """Calculate bonus for balanced unit composition."""
        unit_counts = {}
        preferred_units = self.race_specific_config.get(
            self.race_type.value, {}).get("preferred_units", [])

        # Count units
        for gene in genes:
            if gene["type"] == "build_unit":
                unit = gene["unit"]
                unit_counts[unit] = unit_counts.get(unit, 0) + 1

        # Calculate diversity bonus
        total_units = sum(unit_counts.values())
        if total_units == 0:
            return 0.0

        diversity = len(unit_counts) / max(total_units, 1)

        # Calculate preferred unit bonus
        preferred_bonus = 0.0
        for unit in preferred_units:
            if unit in unit_counts:
                preferred_bonus += unit_counts[unit] / total_units

        # Scale to 0-2 range
        return (diversity * 0.5 + preferred_bonus * 0.5) * 2.0

    def _calculate_build_order_smoothness(self, genes: List[Dict[str, Any]], race) -> float:
        """Calculate bonus for smooth build order progression."""
        if len(genes) < 2:
            return 0.0

        # Sort genes by time
        sorted_genes = sorted(genes, key=lambda g: g.get("time", 0))

        # Calculate time gaps
        time_gaps = []
        for i in range(1, len(sorted_genes)):
            gap = sorted_genes[i]["time"] - sorted_genes[i-1]["time"]
            time_gaps.append(gap)

        if not time_gaps:
            return 0.0

        # Calculate smoothness (lower gaps = higher smoothness)
        avg_gap = sum(time_gaps) / len(time_gaps)
        smoothness = max(0, 10 - avg_gap) / 10  # Normalize to 0-1

        return smoothness

    def _chromosome_to_commands(self, chromosome: GAChromosome) -> List[SC2Command]:
        """Convert chromosome to SC2 commands."""
        commands = []

        for gene in chromosome.genes:
            if gene["type"] == "build_unit":
                # Create build unit command
                command = SC2Command(
                    command_type=CommandType.BUILD_UNIT,
                    time=gene["time"],
                    data={"unit_name": gene["unit"]}
                )
                commands.append(command)
            elif gene["type"] == "build_building":
                # Create build building command
                command = SC2Command(
                    command_type=CommandType.BUILD_BUILDING,
                    time=gene["time"],
                    data={"building_name": gene["building"]}
                )
                commands.append(command)
            elif gene["type"] == "research_upgrade":
                # Create research upgrade command
                command = SC2Command(
                    command_type=CommandType.RESEARCH_UPGRADE,
                    time=gene["time"],
                    data={"upgrade_name": gene["upgrade"]}
                )
                commands.append(command)

        return commands

    def run_generation(self):
        """Run a single generation of the genetic algorithm with race-specific settings."""
        if not self.population:
            return

        # Evaluate all chromosomes in parallel
        self._evaluate_population_parallel()

        # Sort population by fitness
        self.population.sort_by_fitness()

        # Create new population through selection, crossover, and mutation
        new_population = GAPopulation(self.configuration.population_size)

        # Elitism: keep best individuals (race-specific elite size)
        race_config = self.race_specific_config.get(self.race_type.value, {})
        elite_size_ratio = race_config.get("elite_size", 0.1)
        elite_count = max(
            1, int(self.configuration.population_size * elite_size_ratio))

        for i in range(elite_count):
            new_population.set_chromosome(
                i, self.population.get_chromosome(i).copy())

        # Generate rest of population
        for i in range(elite_count, self.configuration.population_size):
            # Selection
            parent1 = self._select_parent(self.configuration.selection_method)
            parent2 = self._select_parent(self.configuration.selection_method)

            # Crossover
            if random.random() < self.configuration.crossover_rate:
                child = self._crossover(
                    parent1, parent2, self.configuration.crossover_method)
            else:
                child = parent1.copy()

            # Mutation
            if random.random() < self.configuration.mutation_rate:
                self._mutate(child, self.configuration.mutation_method)

            new_population.set_chromosome(i, child)

        self.population = new_population
        self.current_generation += 1

    def _evaluate_population_parallel(self):
        """Evaluate the entire population in parallel for better performance."""
        chromosomes = []
        for i in range(self.configuration.population_size):
            chromosome = self.population.get_chromosome(i)
            chromosomes.append((i, chromosome))

        # Use ThreadPoolExecutor for parallel evaluation
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(cpu_count(), 8)) as executor:
            # Submit all fitness evaluations
            future_to_chromosome = {
                executor.submit(self._evaluate_single_chromosome, chrom): (idx, chrom)
                for idx, chrom in chromosomes
            }

            # Collect results
            for future in concurrent.futures.as_completed(future_to_chromosome):
                idx, chromosome = future_to_chromosome[future]
                try:
                    fitness = future.result()
                    chromosome.set_fitness(fitness)

                    # Update best chromosome
                    if fitness > self.best_fitness:
                        self.best_fitness = fitness
                        self.best_chromosome = chromosome.copy()

                except Exception as e:
                    print(f"Error evaluating chromosome {idx}: {e}")
                    chromosome.set_fitness(0.0)

    def _evaluate_single_chromosome(self, chromosome: GAChromosome) -> float:
        """Evaluate a single chromosome's fitness."""
        return self.evaluate_fitness(chromosome)

    def _tournament_selection(self) -> GAChromosome:
        """Perform tournament selection."""
        tournament_size = 3
        tournament = []

        for _ in range(tournament_size):
            index = random.randint(0, self.configuration.population_size - 1)
            tournament.append(self.population.get_chromosome(index))

        # Return the best chromosome from tournament
        return max(tournament, key=lambda c: c.get_fitness())

    def _roulette_wheel_selection(self) -> GAChromosome:
        """Perform roulette wheel selection based on fitness."""
        # Calculate total fitness
        total_fitness = 0.0
        valid_chromosomes = []

        for i in range(self.configuration.population_size):
            chromosome = self.population.get_chromosome(i)
            if chromosome and chromosome.get_fitness() > 0:
                total_fitness += chromosome.get_fitness()
                valid_chromosomes.append(chromosome)

        if not valid_chromosomes:
            # Fallback to random selection if no valid fitness
            index = random.randint(0, self.configuration.population_size - 1)
            return self.population.get_chromosome(index)

        # Generate random value
        random_value = random.uniform(0, total_fitness)

        # Find chromosome based on cumulative fitness
        cumulative_fitness = 0.0
        for chromosome in valid_chromosomes:
            cumulative_fitness += chromosome.get_fitness()
            if cumulative_fitness >= random_value:
                return chromosome

        # Fallback to last chromosome
        return valid_chromosomes[-1]

    def _rank_based_selection(self) -> GAChromosome:
        """Perform rank-based selection."""
        # Get valid chromosomes and sort by fitness
        valid_chromosomes = []
        for i in range(self.configuration.population_size):
            chromosome = self.population.get_chromosome(i)
            if chromosome:
                valid_chromosomes.append(chromosome)

        if not valid_chromosomes:
            # Fallback to random selection
            index = random.randint(0, self.configuration.population_size - 1)
            return self.population.get_chromosome(index)

        # Sort by fitness (descending)
        valid_chromosomes.sort(key=lambda c: c.get_fitness(), reverse=True)

        # Calculate rank probabilities (linear ranking)
        population_size = len(valid_chromosomes)
        # Controls selection pressure (1.0 = uniform, 2.0 = deterministic)
        selection_pressure = self.configuration.selection_pressure

        # Calculate rank probabilities
        rank_probabilities = []
        for rank in range(population_size):
            # Linear ranking formula: P(rank) = (2 - s) / n + 2 * (s - 1) * (n - rank - 1) / (n * (n - 1))
            probability = (2 - selection_pressure) / population_size + \
                2 * (selection_pressure - 1) * (population_size -
                                                rank - 1) / (population_size * (population_size - 1))
            rank_probabilities.append(probability)

        # Select based on rank probabilities
        random_value = random.random()
        cumulative_probability = 0.0

        for i, probability in enumerate(rank_probabilities):
            cumulative_probability += probability
            if cumulative_probability >= random_value:
                return valid_chromosomes[i]

        # Fallback to best chromosome
        return valid_chromosomes[0]

    def _select_parent(self, selection_method: str = "tournament") -> GAChromosome:
        """Select a parent using the specified selection method."""
        if selection_method == "roulette":
            return self._roulette_wheel_selection()
        elif selection_method == "rank":
            return self._rank_based_selection()
        else:  # Default to tournament selection
            return self._tournament_selection()

    def _crossover(self, parent1: GAChromosome, parent2: GAChromosome, crossover_method: str = "single_point") -> GAChromosome:
        """Perform crossover between two parents using the specified method."""
        if crossover_method == "two_point":
            return self._two_point_crossover(parent1, parent2)
        elif crossover_method == "uniform":
            return self._uniform_crossover(parent1, parent2)
        elif crossover_method == "order_based":
            return self._order_based_crossover(parent1, parent2)
        else:  # Default to single-point crossover
            return self._single_point_crossover(parent1, parent2)

    def _single_point_crossover(self, parent1: GAChromosome, parent2: GAChromosome) -> GAChromosome:
        """Perform single-point crossover between two parents."""
        child = GAChromosome()

        genes1 = parent1.get_genes()
        genes2 = parent2.get_genes()

        if not genes1 or not genes2:
            return parent1.copy()

        crossover_point = random.randint(0, min(len(genes1), len(genes2)))

        # Take first part from parent1
        child.genes = genes1[:crossover_point].copy()

        # Take second part from parent2
        child.genes.extend(genes2[crossover_point:].copy())

        return child

    def _two_point_crossover(self, parent1: GAChromosome, parent2: GAChromosome) -> GAChromosome:
        """Perform two-point crossover between two parents."""
        child = GAChromosome()

        genes1 = parent1.get_genes()
        genes2 = parent2.get_genes()

        if not genes1 or not genes2:
            return parent1.copy()

        min_length = min(len(genes1), len(genes2))
        if min_length < 2:
            return self._single_point_crossover(parent1, parent2)

        # Select two crossover points
        point1 = random.randint(0, min_length - 1)
        point2 = random.randint(point1 + 1, min_length)

        # Take genes from parent1 between point1 and point2
        child.genes = genes1[point1:point2].copy()

        # Add remaining genes from parent2 (avoiding duplicates)
        used_genes = set(gene.get("unit", gene.get(
            "building", gene.get("upgrade", ""))) for gene in child.genes)

        for gene in genes2:
            gene_key = gene.get("unit", gene.get(
                "building", gene.get("upgrade", "")))
            if gene_key not in used_genes:
                child.genes.append(gene.copy())
                used_genes.add(gene_key)

        return child

    def _uniform_crossover(self, parent1: GAChromosome, parent2: GAChromosome) -> GAChromosome:
        """Perform uniform crossover between two parents."""
        child = GAChromosome()

        genes1 = parent1.get_genes()
        genes2 = parent2.get_genes()

        if not genes1 or not genes2:
            return parent1.copy()

        # For each gene position, randomly choose from either parent
        max_length = max(len(genes1), len(genes2))

        for i in range(max_length):
            if random.random() < 0.5:
                # Take from parent1
                if i < len(genes1):
                    child.genes.append(genes1[i].copy())
            else:
                # Take from parent2
                if i < len(genes2):
                    child.genes.append(genes2[i].copy())

        return child

    def _order_based_crossover(self, parent1: GAChromosome, parent2: GAChromosome) -> GAChromosome:
        """Perform order-based crossover for build orders."""
        child = GAChromosome()

        genes1 = parent1.get_genes()
        genes2 = parent2.get_genes()

        if not genes1 or not genes2:
            return parent1.copy()

        # Create a mapping of unique commands
        unique_commands = {}
        for gene in genes1 + genes2:
            key = gene.get("unit", gene.get(
                "building", gene.get("upgrade", "")))
            if key not in unique_commands:
                unique_commands[key] = gene.copy()

        # Select a subset of genes from parent1 to preserve order
        subset_size = random.randint(1, len(genes1))
        selected_indices = random.sample(range(len(genes1)), subset_size)
        selected_genes = [genes1[i] for i in selected_indices]

        # Create child by preserving order of selected genes from parent1
        # and filling remaining positions with genes from parent2 in their order
        used_genes = set()
        child.genes = []

        # Add selected genes from parent1 in their original order
        for gene in selected_genes:
            key = gene.get("unit", gene.get(
                "building", gene.get("upgrade", "")))
            child.genes.append(gene.copy())
            used_genes.add(key)

        # Fill remaining positions with genes from parent2 in their order
        for gene in genes2:
            key = gene.get("unit", gene.get(
                "building", gene.get("upgrade", "")))
            if key not in used_genes:
                child.genes.append(gene.copy())
                used_genes.add(key)

        return child

    def _mutate(self, chromosome: GAChromosome, mutation_method: str = "random"):
        """Perform mutation on a chromosome using the specified method."""
        if mutation_method == "swap":
            self._swap_mutation(chromosome)
        elif mutation_method == "insert":
            self._insert_mutation(chromosome)
        elif mutation_method == "inversion":
            self._inversion_mutation(chromosome)
        else:  # Default to random mutation
            self._random_mutation(chromosome)

    def _random_mutation(self, chromosome: GAChromosome):
        """Perform random mutation on a chromosome."""
        genes = chromosome.get_genes()

        if not genes:
            return

        # Random mutation: change a random gene
        mutation_index = random.randint(0, len(genes) - 1)
        race_config = self.race_specific_config.get(self.race_type.value, {})
        preferred_units = race_config.get("preferred_units", [])
        preferred_buildings = race_config.get("preferred_buildings", [])
        genes[mutation_index] = self._create_race_aware_command(
            preferred_units, preferred_buildings)

    def _swap_mutation(self, chromosome: GAChromosome):
        """Perform swap mutation on a chromosome."""
        genes = chromosome.get_genes()

        if len(genes) < 2:
            return

        # Swap two random genes
        index1 = random.randint(0, len(genes) - 1)
        index2 = random.randint(0, len(genes) - 1)

        if index1 != index2:
            genes[index1], genes[index2] = genes[index2], genes[index1]

    def _insert_mutation(self, chromosome: GAChromosome):
        """Perform insert mutation on a chromosome."""
        genes = chromosome.get_genes()

        if len(genes) < 2:
            return

        # Select a random gene and insert it at a random position
        source_index = random.randint(0, len(genes) - 1)
        target_index = random.randint(0, len(genes) - 1)

        if source_index != target_index:
            gene = genes.pop(source_index)
            genes.insert(target_index, gene)

    def _inversion_mutation(self, chromosome: GAChromosome):
        """Perform inversion mutation on a chromosome."""
        genes = chromosome.get_genes()

        if len(genes) < 2:
            return

        # Select a random segment and invert it
        start_index = random.randint(0, len(genes) - 1)
        end_index = random.randint(start_index, len(genes) - 1)

        if start_index != end_index:
            # Invert the segment
            genes[start_index:end_index +
                  1] = reversed(genes[start_index:end_index + 1])

    def optimize(self) -> Dict[str, Any]:
        """Run the complete optimization process."""
        start_time = time.time()

        # Initialize population
        self.initialize_population()

        # Run generations
        for generation in range(self.configuration.generations):
            self.run_generation()

            # Optimize memory usage every 50 generations
            if generation % 50 == 0 and generation > 0:
                self.optimize_memory_usage()

            # Print progress
            if generation % 10 == 0:
                print(
                    f"Generation {generation}: Best fitness = {self.best_fitness:.2f}")

        end_time = time.time()

        return {
            "best_fitness": self.best_fitness,
            "best_chromosome": self.best_chromosome.to_dict() if self.best_chromosome else None,
            "generations": self.current_generation,
            "time_taken": end_time - start_time,
            "race_type": self.race_type.value
        }

    def optimize_with_progress(self, progress_callback: Optional[Callable] = None) -> Dict[str, Any]:
        """Run optimization with progress updates."""
        start_time = time.time()

        # Initialize population
        self.initialize_population()

        # Run generations
        for generation in range(self.configuration.generations):
            self.run_generation()

            # Optimize memory usage every 50 generations
            if generation % 50 == 0 and generation > 0:
                self.optimize_memory_usage()

            # Call progress callback
            if progress_callback:
                progress_callback(
                    self.configuration.population_size,
                    generation + 1,
                    self.best_fitness
                )

        end_time = time.time()

        return {
            "best_fitness": self.best_fitness,
            "best_chromosome": self.best_chromosome.to_dict() if self.best_chromosome else None,
            "generations": self.current_generation,
            "time_taken": end_time - start_time,
            "race_type": self.race_type.value
        }

    def get_best_chromosome(self) -> Optional[GAChromosome]:
        """Get the best chromosome found so far."""
        return self.best_chromosome

    def get_best_fitness(self) -> float:
        """Get the best fitness found so far."""
        return self.best_fitness

    def get_race_specific_stats(self) -> Dict[str, Any]:
        """Get race-specific optimization statistics."""
        race_config = self.race_specific_config.get(self.race_type.value, {})
        return {
            "race_type": self.race_type.value,
            "mutation_rate": self.configuration.mutation_rate,
            "crossover_rate": self.configuration.crossover_rate,
            "selection_pressure": self.configuration.selection_pressure,
            "preferred_units": race_config.get("preferred_units", []),
            "preferred_buildings": race_config.get("preferred_buildings", []),
            "tech_path_weights": race_config.get("tech_path_weights", {})
        }
