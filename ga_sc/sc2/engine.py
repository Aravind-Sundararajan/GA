"""
SC2Engine class for StarCraft 2 game simulation.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import math
from functools import lru_cache

from ga_sc.sc2.version import SC2Version
from ga_sc.sc2.race_types import RaceType
from ga_sc.sc2.race_info import RACE_INFO_MAP
from ga_sc.sc2.state import SC2State
from ga_sc.sc2.command import SC2Command, CommandType
from ga_sc.sc2.target import SC2Target


class ScoutingWorkerType(Enum):
    """Enumeration of scouting worker behaviors."""
    NONE = "None"
    DIES = "Dies"
    RETURNS = "Returns"


@dataclass
class SC2Engine:
    """
    Main engine for StarCraft 2 game simulation.

    This corresponds to the C++ SC2Engine class and handles game state
    simulation, command execution, and fitness calculation.
    """

    version: SC2Version
    current_state: Optional[SC2State] = None
    target: Optional[SC2Target] = None
    commands: List[SC2Command] = field(default_factory=list)
    fitness_weights: Dict[str, float] = field(default_factory=dict)

    def __post_init__(self):
        """Initialize the engine after creation."""
        # Initialize with default Protoss race and data
        from ga_sc.sc2.race_types import RaceType
        from ga_sc.sc2.race_data import RACE_DATA
        from ga_sc.sc2.enums import SC2Race

        # Use Protoss as default race
        default_race = RaceType.PROTOSS
        default_race_data = RACE_DATA.get(default_race, {})

        # Convert RaceType to SC2Race
        sc2_race = SC2Race.PROTOSS  # Default to Protoss
        self.current_state = SC2State(sc2_race, default_race_data)

    def set_target(self, target_data: Dict[str, Any]):
        """Set the optimization target."""
        self.target = SC2Target.from_dict(target_data)

    def add_command(self, command: SC2Command):
        """Add a command to the execution queue."""
        self.commands.append(command)

    def clear_commands(self):
        """Clear all commands."""
        self.commands.clear()

    def execute_commands(self, max_time: float = 600.0) -> Dict[str, Any]:
        """Execute all commands and return results."""
        if not self.current_state:
            return {
                "success": False,
                "final_time": 0.0,
                "final_supply": 0,
                "units": {},
                "buildings": {},
                "fitness": 0.0,
                "errors": ["No current state available"],
                "failed_commands": 0,
                "total_commands": 0
            }

        results = {
            "success": False,
            "final_time": 0.0,
            "final_supply": 0,
            "units": {},
            "buildings": {},
            "fitness": 0.0,
            "errors": [],
            "failed_commands": 0,
            "total_commands": 0
        }

        # Reset state
        self.current_state.reset()

        # Execute commands in order
        for i, command in enumerate(self.commands):
            if self.current_state.time > max_time:
                break

            results["total_commands"] += 1
            success = self._execute_command(command)
            print(
                f"DEBUG: Command {i+1}: {command.command_type} - {'SUCCESS' if success else 'FAILED'}")
            if not success:
                results["errors"].append(
                    f"Failed to execute command: {command}")
                results["failed_commands"] += 1

        # Get final state
        results["final_time"] = self.current_state.time
        results["final_supply"] = self.current_state.supply
        results["units"] = self.current_state.units.copy()
        results["buildings"] = self.current_state.buildings.copy()

        # Calculate fitness if target is set
        if self.target:
            results["fitness"] = self._calculate_fitness(results)

        results["success"] = True

        return results

    def _execute_command(self, command: SC2Command) -> bool:
        """Execute a single command."""
        if not self.current_state:
            return False

        # Apply command to current state
        return command.execute(self.current_state)

    def _calculate_fitness(self, results: Dict[str, Any] = None) -> float:
        """Calculate enhanced fitness based on target and multiple objectives."""
        if not self.target:
            return 0.0

        # Strong penalty for failed commands
        command_validity_penalty = 0.0
        if results and results.get("total_commands", 0) > 0:
            failure_rate = results.get(
                "failed_commands", 0) / results.get("total_commands", 1)
            # Gradual penalty for failure rates - less harsh initially
            if failure_rate > 0.8:  # Only heavily penalize if >80% commands fail
                command_validity_penalty = 500 * \
                    (failure_rate - 0.8) * 5  # Scale penalty
            else:
                # Light penalty for moderate failures
                command_validity_penalty = 50 * failure_rate

        # Multi-objective fitness calculation
        fitness_components = {
            "waypoint": self._calculate_waypoint_fitness(),
            "time": self._calculate_time_fitness(),
            "supply": self._calculate_supply_fitness(),
            "units": self._calculate_unit_fitness(),
            "apm": self._calculate_apm_fitness(),
            "economy": self._calculate_economic_fitness(),
            "smoothness": self._calculate_build_order_smoothness()
        }

        # Weighted combination of fitness components
        weights = {
            "waypoint": 0.25,
            "time": 0.15,
            "supply": 0.15,
            "units": 0.20,
            "apm": 0.10,
            "economy": 0.10,
            "smoothness": 0.05
        }

        total_fitness = 0.0
        for component, weight in weights.items():
            total_fitness += fitness_components[component] * weight

        # Apply command validity penalty
        total_fitness = max(0.0, total_fitness - command_validity_penalty)

        return total_fitness

    def get_multi_objective_fitness(self) -> Dict[str, float]:
        """Get individual fitness components for multi-objective optimization."""
        if not self.target:
            return {}

        return {
            "waypoint": self._calculate_waypoint_fitness(),
            "time": self._calculate_time_fitness(),
            "supply": self._calculate_supply_fitness(),
            "units": self._calculate_unit_fitness(),
            "apm": self._calculate_apm_fitness(),
            "economy": self._calculate_economic_fitness(),
            "smoothness": self._calculate_build_order_smoothness()
        }

    def set_fitness_weights(self, weights: Dict[str, float]):
        """Set custom weights for fitness components."""
        self.fitness_weights = weights

    def calculate_weighted_fitness(self, weights: Dict[str, float]) -> float:
        """Calculate fitness with custom weights."""
        if not self.target:
            return 0.0

        fitness_components = self.get_multi_objective_fitness()

        total_fitness = 0.0
        total_weight = sum(weights.values())

        if total_weight > 0:
            for component, weight in weights.items():
                if component in fitness_components:
                    total_fitness += fitness_components[component] * (
                        weight / total_weight)

        return total_fitness

    def _calculate_waypoint_fitness(self) -> float:
        """Calculate fitness based on waypoint achievements."""
        if not self.target:
            return 0.0

        fitness = 0.0
        current_time = self.current_state.time

        # Check if waypoints exist in target
        waypoints = self.target.waypoints
        if not waypoints:
            # No waypoints defined, return base fitness
            return 100.0

        # Check if waypoints are achieved within time constraints
        for waypoint in waypoints:
            waypoint_time = waypoint.time
            waypoint_supply = waypoint.supply
            waypoint_units = waypoint.units

            # Time-based waypoint scoring
            if current_time <= waypoint_time:
                time_bonus = 1000 * (1.0 - current_time / waypoint_time)
                fitness += time_bonus
            else:
                time_penalty = 1000 * \
                    (current_time - waypoint_time) / waypoint_time
                fitness += max(0, 1000 - time_penalty)

            # Supply-based waypoint scoring
            if self.current_state.supply >= waypoint_supply:
                supply_bonus = 500
                fitness += supply_bonus
            else:
                supply_penalty = 500 * \
                    (waypoint_supply - self.current_state.supply) / waypoint_supply
                fitness += max(0, 500 - supply_penalty)

            # Unit-based waypoint scoring
            current_units = self._get_unit_counts()
            for unit_name, target_count in waypoint_units.items():
                actual_count = current_units.get(unit_name, 0)
                if actual_count >= target_count:
                    unit_bonus = 200
                    fitness += unit_bonus
                else:
                    unit_penalty = 200 * \
                        (target_count - actual_count) / target_count
                    fitness += max(0, 200 - unit_penalty)

            # Building-based waypoint scoring
            waypoint_buildings = waypoint.buildings
            waypoint_upgrades = waypoint.upgrades
            current_buildings = self._get_building_counts()
            
            for building_name, target_count in waypoint_buildings.items():
                actual_count = current_buildings.get(building_name, 0)
                if actual_count >= target_count:
                    building_bonus = 150
                    fitness += building_bonus
                else:
                    building_penalty = 150 * \
                        (target_count - actual_count) / target_count
                    fitness += max(0, 150 - building_penalty)

        return fitness

    def _calculate_time_fitness(self) -> float:
        """Calculate time-based fitness."""
        if not self.target:
            return 0.0

        target_time = self.target.target_time
        actual_time = self.current_state.time
        time_diff = abs(actual_time - target_time)

        # Exponential decay for time difference
        # 60 seconds tolerance
        time_fitness = 1000 * math.exp(-time_diff / 60.0)
        return time_fitness

    def _calculate_supply_fitness(self) -> float:
        """Calculate supply-based fitness."""
        if not self.target:
            return 0.0

        target_supply = self.target.target_supply
        actual_supply = self.current_state.supply
        supply_diff = abs(actual_supply - target_supply)

        # Linear penalty for supply difference
        supply_fitness = max(0, 1000 - supply_diff * 10)
        return supply_fitness

    def _calculate_unit_fitness(self) -> float:
        """Calculate enhanced unit-based fitness."""
        if not self.target:
            return 0.0

        fitness = 0.0

        # Get current unit counts
        current_units = self._get_unit_counts()

        # Compare current units with target units
        for unit_name, target_count in self.target.units.items():
            actual_count = current_units.get(unit_name, 0)

            if actual_count >= target_count:
                # Bonus for exceeding target
                excess_bonus = min(50, (actual_count - target_count) * 5)
                fitness += 100 + excess_bonus
            else:
                # Penalty for missing target
                unit_penalty = (target_count - actual_count) * 15
                fitness += max(0, 100 - unit_penalty)

        # Bonus for unit composition balance
        composition_bonus = self._calculate_unit_composition_bonus()
        fitness += composition_bonus

        return fitness

    def _get_unit_counts(self) -> Dict[str, int]:
        """Get current unit counts as a dictionary."""
        unit_counts = {}
        for i, unit_list in enumerate(self.current_state.units):
            unit_name = unit_list.unit_data.get_name()
            unit_counts[unit_name] = len(unit_list)

        return unit_counts

    def _get_building_counts(self) -> Dict[str, int]:
        """Get current building counts as a dictionary."""
        building_counts = {}
        for i, building_list in enumerate(self.current_state.buildings):
            building_name = building_list.building_data.get_name()
            building_counts[building_name] = len(building_list)

        return building_counts

    def _calculate_unit_composition_bonus(self) -> float:
        """Calculate bonus for balanced unit composition."""

        bonus = 0.0
        units = self._get_unit_counts()

        # Check for balanced army composition
        combat_units = sum(units.get(unit, 0) for unit in [
                           "Zealot", "Stalker", "Adept", "Sentry", "Marine", "Marauder", "Zergling", "Roach"])
        worker_units = sum(units.get(unit, 0)
                           for unit in ["Probe", "SCV", "Drone"])

        if combat_units > 0 and worker_units > 0:
            # Bonus for having both combat and worker units
            ratio = min(combat_units / worker_units,
                        worker_units / combat_units)
            bonus += 100 * ratio

        return bonus

    def _calculate_apm_fitness(self) -> float:
        """Calculate APM-based fitness."""
        if not self.commands:
            return 0.0

        # Calculate APM based on command frequency
        total_time = self.current_state.time
        if total_time <= 0:
            return 0.0

        command_count = len(self.commands)
        apm = (command_count / total_time) * 60  # Convert to APM

        # Optimal APM range is 100-200
        if 100 <= apm <= 200:
            apm_fitness = 1000
        elif apm < 100:
            # Penalty for low APM
            apm_fitness = max(0, 1000 - (100 - apm) * 5)
        else:
            # Penalty for excessive APM
            apm_fitness = max(0, 1000 - (apm - 200) * 2)

        return apm_fitness

    def _calculate_economic_fitness(self) -> float:
        """Calculate economic efficiency fitness."""

        fitness = 0.0
        state = self.current_state

        # Resource efficiency
        # Normalize to 1000 minerals
        minerals_efficiency = min(1.0, state.minerals / 1000)
        gas_efficiency = min(1.0, state.gas / 500)  # Normalize to 500 gas

        resource_fitness = (minerals_efficiency + gas_efficiency) * 500
        fitness += resource_fitness

        # Worker efficiency
        units = self._get_unit_counts()
        worker_count = sum(units.get(unit, 0)
                           for unit in ["Probe", "SCV", "Drone"])
        if worker_count > 0:
            # Bonus for having workers
            worker_bonus = min(200, worker_count * 5)
            fitness += worker_bonus

        # Base efficiency
        buildings = self._get_building_counts()
        base_count = sum(buildings.get(building, 0)
                         for building in ["Nexus", "CommandCenter", "Hatchery"])
        if base_count > 0:
            # Bonus for having bases
            base_bonus = min(300, base_count * 100)
            fitness += base_bonus

        return fitness

    def _calculate_build_order_smoothness(self) -> float:
        """Calculate build order smoothness fitness."""
        if not self.commands:
            return 0.0

        fitness = 0.0
        commands = self.commands

        # Check for command timing consistency
        timing_penalties = 0
        for i in range(1, len(commands)):
            time_diff = commands[i].time - commands[i-1].time
            if time_diff < 0:
                # Penalty for out-of-order commands
                timing_penalties += 50
            elif time_diff > 30:
                # Penalty for long gaps between commands
                timing_penalties += (time_diff - 30) * 2

        fitness += max(0, 1000 - timing_penalties)

        # Check for command type diversity
        command_types = [cmd.command_type for cmd in commands]
        unique_types = len(set(command_types))
        diversity_bonus = min(200, unique_types * 20)
        fitness += diversity_bonus

        # Check for logical command sequences
        sequence_bonus = self._calculate_sequence_bonus(commands)
        fitness += sequence_bonus

        return fitness

    def _calculate_sequence_bonus(self, commands: List[SC2Command]) -> float:
        """Calculate bonus for logical command sequences."""
        bonus = 0.0

        for i in range(1, len(commands)):
            prev_cmd = commands[i-1]
            curr_cmd = commands[i]

            # Bonus for logical building sequences
            if (prev_cmd.command_type == CommandType.BUILD_BUILDING and
                    curr_cmd.command_type == CommandType.BUILD_UNIT):
                # Building followed by unit production is logical
                bonus += 10

            # Bonus for upgrade sequences
            if (prev_cmd.command_type == CommandType.BUILD_BUILDING and
                    curr_cmd.command_type == CommandType.RESEARCH_UPGRADE):
                # Building followed by upgrade research is logical
                bonus += 15

        return min(200, bonus)

    def get_state(self) -> Optional[SC2State]:
        """Get the current game state."""
        return self.current_state

    def reset(self):
        """Reset the engine to initial state."""
        if self.current_state:
            self.current_state.reset()
        self.commands.clear()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "version": self.version.to_dict(),
            "commands": [cmd.to_dict() for cmd in self.commands],
            "target": self.target.to_dict() if self.target else None
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SC2Engine':
        """Create from dictionary."""
        version = SC2Version.from_dict(data["version"])
        engine = cls(version)

        if data.get("target"):
            engine.target = SC2Target.from_dict(data["target"])

        engine.commands = [SC2Command.from_dict(
            cmd) for cmd in data.get("commands", [])]

        return engine
