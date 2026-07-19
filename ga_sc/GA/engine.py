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
from ..sc2.engine import SC2Engine
from ..sc2.command import SC2Command, CommandType
from ..sc2.race_manager import race_manager
from ..sc2.race_types import RaceType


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
        self._load_xml_data()
        self._initialize_race_specific_config()

    def _load_xml_data(self):
        """Load XML data for cost-aware command generation."""
        try:
            from ga_sc.data import SC2DataLoader
            self.data_loader = SC2DataLoader()
            self.xml_data = {
                'units': {},
                'buildings': {},
                'research': {},
                'costs': {},
                'requirements': {}
            }

            # Load race-specific data
            race_name = self.race_type.value
            units_data = self.data_loader.get_units(race_name)
            buildings_data = self.data_loader.get_buildings(race_name)
            research_data = self.data_loader.get_research(race_name)

            # Extract units for the specific race
            units = units_data.get(race_name, [])
            buildings = buildings_data.get(race_name, [])
            research = research_data.get(race_name, [])

            # Store data with costs and requirements
            for unit in units:
                unit_name = unit['name']
                self.xml_data['units'][unit_name] = unit
                self.xml_data['costs'][unit_name] = {
                    'minerals': unit.get('mineral_cost', 0),
                    'gas': unit.get('gas_cost', 0),
                    'supply': unit.get('supply_cost', 0),
                    'build_time': unit.get('build_time', 0)
                }
                if 'requirements' in unit:
                    self.xml_data['requirements'][unit_name] = unit['requirements']

            for building in buildings:
                building_name = building['name']
                self.xml_data['buildings'][building_name] = building
                self.xml_data['costs'][building_name] = {
                    'minerals': building.get('mineral_cost', 0),
                    'gas': building.get('gas_cost', 0),
                    'build_time': building.get('build_time', 0)
                }
                if 'requirements' in building:
                    self.xml_data['requirements'][building_name] = building['requirements']

            for upgrade in research:
                upgrade_name = upgrade['name']
                self.xml_data['research'][upgrade_name] = upgrade
                self.xml_data['costs'][upgrade_name] = {
                    'minerals': upgrade.get('mineral_cost', 0),
                    'gas': upgrade.get('gas_cost', 0),
                    'research_time': upgrade.get('research_time', 0)
                }
                if 'requirements' in upgrade:
                    self.xml_data['requirements'][upgrade_name] = upgrade['requirements']

            print(
                f"[SUCCESS] Loaded XML data: {len(self.xml_data['units'])} units, {len(self.xml_data['buildings'])} buildings, {len(self.xml_data['research'])} upgrades")
        except Exception as e:
            print(f"[WARNING] Failed to load XML data: {e}")
            # Initialize with empty data structure
            self.xml_data = {
                'units': {},
                'buildings': {},
                'research': {},
                'costs': {},
                'requirements': {}
            }

    def _initialize_race_specific_config(self):
        """Initialize race-specific configuration with dynamic preferred units from targets and waypoints."""
        race = race_manager.get_race(self.race_type)

        # Get dynamic preferred units from targets and waypoints
        dynamic_preferred_units = self._get_dynamic_preferred_units()
        dynamic_preferred_buildings = self._get_dynamic_preferred_buildings()

        # Race-specific genetic algorithm parameters
        self.race_specific_config = {
            "Protoss": {
                "mutation_rate": 0.15,  # Higher mutation for tech-heavy race
                "crossover_rate": 0.8,  # High crossover for complex builds
                "selection_pressure": 1.8,  # Higher selection pressure
                "elite_size": 0.15,  # Larger elite for stable builds
                "preferred_units": dynamic_preferred_units,
                "preferred_buildings": dynamic_preferred_buildings,
                "tech_path_weights": {
                    "Gateway": 1.0,
                    "Cybernetics Core": 0.9,
                    "Robotics Facility": 0.8,
                    "Stargate": 0.7
                }
            },
            "Terran": {
                "mutation_rate": 0.12,  # Moderate mutation
                "crossover_rate": 0.75,  # Balanced crossover
                "selection_pressure": 1.6,  # Moderate selection pressure
                "elite_size": 0.12,  # Standard elite size
                "preferred_units": dynamic_preferred_units,
                "preferred_buildings": dynamic_preferred_buildings,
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
                "preferred_units": dynamic_preferred_units,
                "preferred_buildings": dynamic_preferred_buildings,
                "tech_path_weights": {
                    "Spawning Pool": 1.0,
                    "Roach Warren": 0.9,
                    "Hydralisk Den": 0.8,
                    "Spire": 0.7
                }
            }
        }

    def _get_dynamic_preferred_units(self) -> List[str]:
        """Get preferred units dynamically from targets and waypoints."""
        preferred_units = set()

        # Add units from target
        target_units = self._get_target_units()
        preferred_units.update(target_units)

        # Add units from waypoints
        waypoint_units = self._get_waypoint_units()
        preferred_units.update(waypoint_units)

        # If no units found in targets/waypoints, use race-specific defaults
        if not preferred_units:
            preferred_units = self._get_race_default_units()

        return list(preferred_units)

    def _get_dynamic_preferred_buildings(self) -> List[str]:
        """Get preferred buildings dynamically from target and waypoint prerequisites."""
        preferred_buildings = set()

        # Add building prerequisites for target units
        target_building_prerequisites = self._get_target_building_prerequisites()
        preferred_buildings.update(target_building_prerequisites)

        # Add building prerequisites for waypoint units
        waypoint_building_prerequisites = self._get_waypoint_building_prerequisites()
        preferred_buildings.update(waypoint_building_prerequisites)

        # Add upgrade prerequisites
        upgrade_prerequisites = self._get_upgrade_prerequisites()
        preferred_buildings.update(upgrade_prerequisites)

        # If no buildings found, use race-specific defaults
        if not preferred_buildings:
            preferred_buildings = self._get_race_default_buildings()

        return list(preferred_buildings)

    def _get_waypoint_units(self) -> List[str]:
        """Get units from waypoints."""
        if not self.sc2_engine.target or not self.sc2_engine.target.waypoints:
            return []

        waypoint_units = set()
        for waypoint in self.sc2_engine.target.waypoints:
            if hasattr(waypoint, 'units') and waypoint.units:
                waypoint_units.update(waypoint.units.keys())
            elif isinstance(waypoint, dict) and 'units' in waypoint:
                waypoint_units.update(waypoint['units'].keys())

        return list(waypoint_units)

    def _get_waypoint_building_prerequisites(self) -> List[str]:
        """Get building prerequisites needed for waypoint units using XML data."""
        waypoint_units = self._get_waypoint_units()
        prerequisites = []

        # Get unit prerequisites from XML data
        for unit in waypoint_units:
            unit_requirements = self.xml_data['requirements'].get(unit, [])
            if unit_requirements:
                prerequisites.extend(unit_requirements)
            else:
                # Fallback to hardcoded requirements if not found in XML
                fallback_requirements = self._get_fallback_unit_requirements(
                    unit)
                prerequisites.extend(fallback_requirements)

        # Add gas-producing buildings if waypoint units require gas
        gas_units = self._get_gas_requiring_units()
        if any(unit in waypoint_units for unit in gas_units):
            gas_building = self._get_gas_building_for_race()
            if gas_building:
                prerequisites.append(gas_building)

        return list(set(prerequisites))  # Remove duplicates

    def _get_fallback_unit_requirements(self, unit: str) -> List[str]:
        """Get fallback unit requirements when XML data is not available."""
        fallback_requirements = {
            "Dark Templar": ["Gateway", "Cybernetics Core", "Templar Archives"],
            "Zealot": ["Gateway"],
            "Stalker": ["Gateway", "Cybernetics Core"],
            "Adept": ["Gateway", "Cybernetics Core"],
            "Sentry": ["Gateway", "Cybernetics Core"],
            "Marine": ["Barracks"],
            "Marauder": ["Barracks", "Tech Lab"],
            "Zergling": ["Spawning Pool"],
            "Roach": ["Spawning Pool", "Roach Warren"]
        }
        return fallback_requirements.get(unit, [])

    def _get_gas_requiring_units(self) -> List[str]:
        """Get list of units that require gas, using XML data when available."""
        gas_units = []

        # Check XML data for units that require gas
        for unit_name, unit_data in self.xml_data['units'].items():
            gas_cost = unit_data.get('gas_cost', 0)
            if gas_cost > 0:
                gas_units.append(unit_name)

        # Fallback to hardcoded list if no XML data
        if not gas_units:
            gas_units = ["Dark Templar", "Stalker",
                         "Adept", "Sentry", "Marauder", "Roach"]

        return gas_units

    def _get_gas_building_for_race(self) -> str:
        """Get the gas-producing building for the current race."""
        if self.race_type == RaceType.PROTOSS:
            return "Assimilator"
        elif self.race_type == RaceType.TERRAN:
            return "Refinery"
        elif self.race_type == RaceType.ZERG:
            return "Extractor"
        else:
            return "Assimilator"  # Default to Protoss

    def _get_race_default_units(self) -> List[str]:
        """Get race-specific default units when no targets/waypoints are specified."""
        if self.race_type == RaceType.PROTOSS:
            return ["Zealot", "Stalker", "Adept", "Sentry"]
        elif self.race_type == RaceType.TERRAN:
            return ["Marine", "Marauder", "Siege Tank", "Medivac"]
        elif self.race_type == RaceType.ZERG:
            return ["Zergling", "Roach", "Hydralisk", "Mutalisk"]
        else:
            return ["Zealot", "Stalker"]

    def _get_race_default_buildings(self) -> List[str]:
        """Get race-specific default buildings when no targets/waypoints are specified."""
        if self.race_type == RaceType.PROTOSS:
            return ["Gateway", "Cybernetics Core", "Robotics Facility"]
        elif self.race_type == RaceType.TERRAN:
            return ["Barracks", "Factory", "Starport"]
        elif self.race_type == RaceType.ZERG:
            return ["Spawning Pool", "Roach Warren", "Hydralisk Den"]
        else:
            return ["Gateway", "Cybernetics Core"]

    def set_race(self, race_type: RaceType):
        """Set the race type and update configuration accordingly."""
        self.race_type = race_type
        self._initialize_race_specific_config()
        self._apply_race_specific_config()

    def refresh_configuration(self):
        """Refresh the race-specific configuration when targets or waypoints change."""
        self._initialize_race_specific_config()
        self._apply_race_specific_config()

    def set_target(self, target_data: Dict[str, Any]):
        """Set the optimization target and refresh configuration."""
        self.sc2_engine.set_target(target_data)
        # Refresh configuration to update preferred units/buildings based on new target
        self.refresh_configuration()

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
        """Create a data-aware chromosome with proper build order logic."""
        chromosome = GAChromosome()

        # Create a proper build order that follows prerequisites
        build_order = self._create_proper_build_order()

        for command in build_order:
            chromosome.add_command(command)

        return chromosome

    def _create_proper_build_order(self) -> List[Dict[str, Any]]:
        """Create a proper build order that follows game logic and prerequisites."""
        commands = []
        current_time = 0.0

        # Step 1: Build supply first (Pylon for Protoss)
        if self.race_type == RaceType.PROTOSS:
            commands.append({
                "type": "build_building",
                "building": "Pylon",
                "time": current_time
            })
            current_time += 25.0  # Pylon build time

        # Step 2: Build basic production building
        if self.race_type == RaceType.PROTOSS:
            commands.append({
                "type": "build_building",
                "building": "Gateway",
                "time": current_time
            })
            current_time += 45.0  # Gateway build time

        # Step 3: Build workers
        for i in range(3):  # Build 3 workers
            commands.append({
                "type": "build_unit",
                "unit": "Probe",
                "time": current_time + i * 17.0  # Probe build time
            })

        # Step 4: Build gas if needed for target units
        target_units = self._get_target_units()
        gas_units = ["Dark Templar", "Stalker", "Adept", "Sentry"]
        if any(unit in target_units for unit in gas_units):
            commands.append({
                "type": "build_building",
                "building": "Assimilator",
                "time": current_time + 50.0
            })

        # Step 5: Build tech buildings for target units
        if "Dark Templar" in target_units:
            commands.append({
                "type": "build_building",
                "building": "Cybernetics Core",
                "time": current_time + 80.0
            })
            commands.append({
                "type": "build_building",
                "building": "Templar Archives",
                "time": current_time + 120.0
            })

        # Step 6: Build target units
        for unit in target_units:
            if unit == "Dark Templar":
                commands.append({
                    "type": "build_unit",
                    "unit": "Dark Templar",
                    "time": current_time + 150.0
                })
            elif unit == "Zealot":
                commands.append({
                    "type": "build_unit",
                    "unit": "Zealot",
                    "time": current_time + 100.0
                })

        return commands

    def _get_basic_infrastructure(self) -> List[str]:
        """Get basic infrastructure buildings that every race needs."""
        if self.race_type == RaceType.PROTOSS:
            return ["Nexus", "Pylon"]
        elif self.race_type == RaceType.TERRAN:
            return ["Command Center", "Supply Depot"]
        elif self.race_type == RaceType.ZERG:
            return ["Hatchery", "Spawning Pool"]
        else:
            return ["Nexus", "Pylon"]

    def _get_basic_buildings(self) -> List[str]:
        """Get basic buildings for the current race."""
        if self.race_type == RaceType.PROTOSS:
            return ["Gateway", "Cybernetics Core"]
        elif self.race_type == RaceType.TERRAN:
            return ["Barracks", "Factory"]
        elif self.race_type == RaceType.ZERG:
            return ["Spawning Pool", "Roach Warren"]
        else:
            return ["Gateway", "Cybernetics Core"]

    def _create_worker_commands(self, min_count: int, max_count: int) -> List[Dict[str, Any]]:
        """Create worker production commands."""
        commands = []
        count = random.randint(min_count, max_count)

        worker_name = "Probe" if self.race_type == RaceType.PROTOSS else "SCV" if self.race_type == RaceType.TERRAN else "Drone"

        for i in range(count):
            commands.append({
                "type": "build_unit",
                "unit": worker_name,
                # Spread out over time
                "time": random.uniform(60 + i * 20, 120 + i * 20)
            })

        return commands

    def _create_unit_commands(self, min_count: int, max_count: int) -> List[Dict[str, Any]]:
        """Create unit production commands using dynamic preferred units."""
        commands = []
        count = random.randint(min_count, max_count)

        # Get dynamic preferred units from configuration
        race_config = self.race_specific_config.get(self.race_type.value, {})
        preferred_units = race_config.get("preferred_units", [])

        # Fallback to race-specific defaults if no preferred units
        if not preferred_units:
            preferred_units = self._get_race_default_units()

        for i in range(count):
            unit = random.choice(preferred_units)
            commands.append({
                "type": "build_unit",
                "unit": unit,
                # Later in the game
                "time": random.uniform(120 + i * 30, 240 + i * 30)
            })

        return commands

    def _create_upgrade_commands(self, min_count: int, max_count: int) -> List[Dict[str, Any]]:
        """Create upgrade research commands using dynamic upgrades from XML data."""
        commands = []
        count = random.randint(min_count, max_count)

        # Get available upgrades from XML data
        available_upgrades = list(self.xml_data['research'].keys())

        # Fallback to race-specific defaults if no upgrades in XML data
        if not available_upgrades:
            available_upgrades = self._get_race_default_upgrades()

        for i in range(count):
            upgrade = random.choice(available_upgrades)
            commands.append({
                "type": "research_upgrade",
                "upgrade": upgrade,
                # Later in the game
                "time": random.uniform(180 + i * 60, 300 + i * 60)
            })

        return commands

    def _get_race_default_upgrades(self) -> List[str]:
        """Get race-specific default upgrades when no XML data is available."""
        if self.race_type == RaceType.PROTOSS:
            return ["Ground Weapons 1", "Ground Armor 1", "Shields 1"]
        elif self.race_type == RaceType.TERRAN:
            return ["Ground Weapons 1", "Ground Armor 1", "Stimpack"]
        elif self.race_type == RaceType.ZERG:
            return ["Melee Weapons 1", "Ground Armor 1", "Metabolic Boost"]
        else:
            return ["Ground Weapons 1", "Ground Armor 1"]

    def _create_race_aware_command(self, preferred_units: List[str], preferred_buildings: List[str]) -> Dict[str, Any]:
        """Create a data-aware command with cost and requirement checking."""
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

        if command_type == "build_unit":
            return self._create_data_aware_unit_command(preferred_units)
        elif command_type == "build_building":
            return self._create_data_aware_building_command(preferred_buildings)
        else:  # research_upgrade
            return self._create_data_aware_upgrade_command()

    def _create_data_aware_unit_command(self, preferred_units: List[str]) -> Dict[str, Any]:
        """Create a unit command with cost and requirement awareness."""
        # Get available units from XML data
        available_units = list(self.xml_data['units'].keys())
        if not available_units:
            return {"type": "build_unit", "unit": "Probe", "time": random.uniform(0, 300)}

        # Prioritize target units if available
        target_units = self._get_target_units()
        if target_units and random.random() < 0.6:  # 60% chance to prioritize target units
            candidate_units = [u for u in target_units if u in available_units]
            if candidate_units:
                unit = random.choice(candidate_units)
            else:
                unit = random.choice(available_units)
        elif preferred_units and random.random() < 0.7:  # 70% chance to use preferred units
            candidate_units = [
                u for u in preferred_units if u in available_units]
            if candidate_units:
                unit = random.choice(candidate_units)
            else:
                unit = random.choice(available_units)
        else:
            # Prefer cheaper units early in the game
            if random.random() < 0.8:  # 80% chance for cheaper units
                cheap_units = [u for u in available_units if self.xml_data['costs'].get(
                    u, {}).get('minerals', 999) <= 150]
                if cheap_units:
                    unit = random.choice(cheap_units)
                else:
                    unit = random.choice(available_units)
            else:
                unit = random.choice(available_units)

        return {
            "type": "build_unit",
            "unit": unit,
            "time": random.uniform(0, 300)
        }

    def _create_data_aware_building_command(self, preferred_buildings: List[str]) -> Dict[str, Any]:
        """Create a building command with cost and requirement awareness."""
        # Get available buildings from XML data
        available_buildings = list(self.xml_data['buildings'].keys())
        if not available_buildings:
            return {"type": "build_building", "building": "Pylon", "time": random.uniform(0, 300)}

        # Prioritize target building prerequisites and upgrade prerequisites
        target_buildings = self._get_target_building_prerequisites()
        upgrade_buildings = self._get_upgrade_prerequisites()
        all_priority_buildings = [
            b for b in target_buildings + upgrade_buildings if b in available_buildings]

        # 50% chance to prioritize target/upgrade buildings
        if all_priority_buildings and random.random() < 0.5:
            building = random.choice(all_priority_buildings)
        elif preferred_buildings and random.random() < 0.8:  # 80% chance to use preferred buildings
            candidate_buildings = [
                b for b in preferred_buildings if b in available_buildings]
            if candidate_buildings:
                building = random.choice(candidate_buildings)
            else:
                building = random.choice(available_buildings)
        else:
            # Prefer cheaper buildings early in the game
            if random.random() < 0.8:  # 80% chance for cheaper buildings
                cheap_buildings = [b for b in available_buildings if self.xml_data['costs'].get(
                    b, {}).get('minerals', 999) <= 200]
                if cheap_buildings:
                    building = random.choice(cheap_buildings)
                else:
                    building = random.choice(available_buildings)
            else:
                building = random.choice(available_buildings)

        return {
            "type": "build_building",
            "building": building,
            "time": random.uniform(0, 300)
        }

    def _create_data_aware_upgrade_command(self) -> Dict[str, Any]:
        """Create an upgrade command with cost and requirement awareness."""
        # Get available upgrades from XML data
        available_upgrades = list(self.xml_data['research'].keys())
        if not available_upgrades:
            return {"type": "research_upgrade", "upgrade": "Ground Weapons 1", "time": random.uniform(0, 300)}

        # Prefer cheaper upgrades early in the game
        if random.random() < 0.8:  # 80% chance for cheaper upgrades
            cheap_upgrades = [u for u in available_upgrades if self.xml_data['costs'].get(
                u, {}).get('minerals', 999) <= 150]
            if cheap_upgrades:
                upgrade = random.choice(cheap_upgrades)
            else:
                upgrade = random.choice(available_upgrades)
        else:
            upgrade = random.choice(available_upgrades)

        return {
            "type": "research_upgrade",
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
        """Get building prerequisites needed for target units using XML data."""
        target_units = self._get_target_units()
        prerequisites = []

        # Get unit prerequisites from XML data
        for unit in target_units:
            unit_requirements = self.xml_data['requirements'].get(unit, [])
            if unit_requirements:
                prerequisites.extend(unit_requirements)
            else:
                # Fallback to hardcoded requirements if not found in XML
                fallback_requirements = self._get_fallback_unit_requirements(
                    unit)
                prerequisites.extend(fallback_requirements)

        # Add gas-producing buildings if target units require gas
        gas_units = self._get_gas_requiring_units()
        if any(unit in target_units for unit in gas_units):
            gas_building = self._get_gas_building_for_race()
            if gas_building:
                prerequisites.append(gas_building)

        return list(set(prerequisites))  # Remove duplicates

    def _get_upgrade_prerequisites(self) -> List[str]:
        """Get building prerequisites needed for upgrades using XML data."""
        prerequisites = []

        # Get upgrade prerequisites from XML data
        for upgrade_name, upgrade_data in self.xml_data['research'].items():
            upgrade_requirements = upgrade_data.get('requirements', [])
            if upgrade_requirements:
                prerequisites.extend(upgrade_requirements)

        # Fallback to race-specific defaults if no XML data
        if not prerequisites:
            if self.race_type == RaceType.PROTOSS:
                prerequisites.extend(
                    ["Forge", "Cybernetics Core", "Twilight Council"])
            elif self.race_type == RaceType.TERRAN:
                prerequisites.extend(["Engineering Bay", "Armory", "Tech Lab"])
            elif self.race_type == RaceType.ZERG:
                prerequisites.extend(
                    ["Evolution Chamber", "Spire", "Ultralisk Cavern"])

        return list(set(prerequisites))  # Remove duplicates

    def _get_valid_upgrades_for_race(self) -> List[str]:
        """Get valid upgrades for the current race."""
        if self.race_type == RaceType.PROTOSS:
            return ["Ground Weapons 1", "Ground Armor 1", "Shields 1"]
        elif self.race_type == RaceType.TERRAN:
            return ["Ground Weapons 1", "Ground Armor 1", "Stimpack"]
        elif self.race_type == RaceType.ZERG:
            return ["Melee Weapons 1", "Ground Armor 1", "Metabolic Boost"]
        else:
            return ["Ground Weapons 1", "Ground Armor 1"]

    def _validate_command(self, command: Dict[str, Any]) -> bool:
        """Validate if a command can be executed given the current state."""
        # Create a temporary state to test the command
        temp_state = self.sc2_engine.current_state.copy(
        ) if self.sc2_engine.current_state else None
        if not temp_state:
            return False

        # Basic data validation using XML data
        if not self._validate_command_data(command):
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

    def _validate_command_data(self, command: Dict[str, Any]) -> bool:
        """Validate command data using XML information."""
        if command["type"] == "build_unit":
            unit_name = command["unit"]
            if unit_name not in self.xml_data['units']:
                return False
            # Check if unit exists in XML data
            return True

        elif command["type"] == "build_building":
            building_name = command["building"]
            if building_name not in self.xml_data['buildings']:
                return False
            # Check if building exists in XML data
            return True

        elif command["type"] == "research_upgrade":
            upgrade_name = command["upgrade"]
            if upgrade_name not in self.xml_data['research']:
                return False
            # Check if upgrade exists in XML data
            return True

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

        # Debug output
        print(f"DEBUG: Chromosome has {len(commands)} commands")
        print(f"DEBUG: SC2 engine results: {results}")
        print(f"DEBUG: Base fitness: {base_fitness}")

        # Apply race-specific fitness modifiers
        race_fitness = self._apply_race_specific_fitness(
            base_fitness, chromosome, results)

        print(f"DEBUG: Final fitness: {race_fitness}")
        return race_fitness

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

        print("  Evaluating population in parallel...")
        # Evaluate all chromosomes in parallel
        self._evaluate_population_parallel()
        print("  Population evaluation completed")

        print("  Sorting population by fitness...")
        # Sort population by fitness
        self.population.sort_by_fitness()
        print("  Population sorted")

        print("  Creating new population...")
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
        print("  New population created")

    def _evaluate_population_parallel(self):
        """Evaluate the entire population in parallel for better performance."""
        print("    Starting parallel evaluation...")
        chromosomes = []
        for i in range(self.configuration.population_size):
            chromosome = self.population.get_chromosome(i)
            chromosomes.append((i, chromosome))

        print(
            f"    Submitting {len(chromosomes)} chromosomes for evaluation...")
        # Use ThreadPoolExecutor for parallel evaluation
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(cpu_count(), 8)) as executor:
            # Submit all fitness evaluations
            future_to_chromosome = {
                executor.submit(self._evaluate_single_chromosome, chrom): (idx, chrom)
                for idx, chrom in chromosomes
            }

            print("    Collecting evaluation results...")
            # Collect results
            completed = 0
            for future in concurrent.futures.as_completed(future_to_chromosome):
                idx, chromosome = future_to_chromosome[future]
                fitness = future.result()
                chromosome.set_fitness(fitness)

                # Update best chromosome
                if fitness > self.best_fitness:
                    self.best_fitness = fitness
                    self.best_chromosome = chromosome.copy()

                completed += 1
                if completed % 10 == 0:
                    print(
                        f"      Completed {completed}/{len(chromosomes)} evaluations")

        print("    Parallel evaluation completed")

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
        print("Starting optimization...")

        # Initialize population
        print("Initializing population...")
        self.initialize_population()
        print("Population initialized")

        # Run generations
        for generation in range(self.configuration.generations):
            print(f"Running generation {generation}...")
            self.run_generation()
            print(f"Generation {generation} completed")

            # Optimize memory usage every 50 generations
            if generation % 50 == 0 and generation > 0:
                self.optimize_memory_usage()

            # Print progress
            if generation % 10 == 0:
                print(
                    f"Generation {generation}: Best fitness = {self.best_fitness:.2f}")

        end_time = time.time()
        print("Optimization completed")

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
