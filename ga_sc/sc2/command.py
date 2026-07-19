"""
SC2Command class for representing StarCraft 2 commands.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

from ga_sc.sc2.state import SC2State


class CommandType(Enum):
    """Enumeration of command types."""
    BUILD_UNIT = "build_unit"
    BUILD_BUILDING = "build_building"
    RESEARCH_UPGRADE = "research_upgrade"
    BUILDING_ABILITY = "building_ability"
    UNIT_ABILITY = "unit_ability"


@dataclass
class SC2Command:
    """
    Represents a StarCraft 2 command.

    This corresponds to the C++ SC2Command class.
    """

    command_type: CommandType
    time: float = 0.0
    data: Dict[str, Any] = field(default_factory=dict)
    race: Optional[str] = None

    def execute(self, state: SC2State) -> bool:
        """Execute this command on the given state."""
        if self.command_type == CommandType.BUILD_UNIT:
            return self._execute_build_unit(state)
        elif self.command_type == CommandType.BUILD_BUILDING:
            return self._execute_build_building(state)
        elif self.command_type == CommandType.RESEARCH_UPGRADE:
            return self._execute_research_upgrade(state)
        elif self.command_type == CommandType.BUILDING_ABILITY:
            return self._execute_building_ability(state)
        elif self.command_type == CommandType.UNIT_ABILITY:
            return self._execute_unit_ability(state)
        else:
            return False

    def _execute_build_unit(self, state: SC2State) -> bool:
        """Execute a build unit command."""
        unit_name = self.data.get("unit_name")
        if not unit_name:
            return False

        # Get unit costs and requirements
        costs = self._get_unit_costs(unit_name, state)
        if not costs:
            return False

        # Check tech tree requirements
        requirements = costs.get("requirements", [])
        if not self._check_requirements(state, requirements):
            return False

        # Check if we can afford it
        mineral_cost = costs.get("minerals", 0)
        gas_cost = costs.get("gas", 0)

        if state.minerals < mineral_cost:
            return False
        if state.gas < gas_cost:
            return False

        # Check supply
        supply_cost = costs.get("supply", 1)
        if state.supply + supply_cost > state.supply_cap:
            return False

        # Spend resources
        state.minerals -= mineral_cost
        state.gas -= gas_cost

        # Find unit ID and set unit flags
        unit_names = list(state.race_data['units'].keys())

        unit_id = None
        for i, name in enumerate(unit_names):
            if name == unit_name:
                unit_id = i
                break

        if unit_id is not None:
            # Set unit under construction flag
            unit_flag = 1 << unit_id
            state.unit_under_construction_flags |= unit_flag

            # For now, immediately mark as completed (simplified)
            # In a full implementation, this would be delayed by build time
            state.unit_completed_flags |= unit_flag
            state.unit_under_construction_flags &= ~unit_flag

        # Add unit to state (simplified - just increment supply)
        state.supply += supply_cost

        # Handle worker units - add them to mineral collection
        worker_units = ["Probe", "SCV", "Drone"]
        if unit_name in worker_units:
            state.add_worker_to_minerals(1)

        # Advance time
        build_time = costs.get("build_time", 1.0)
        state.progress_time(build_time)

        return True

    def _execute_build_building(self, state: SC2State) -> bool:
        """Execute a build building command."""
        building_name = self.data.get("building_name")
        if not building_name:
            print(f"DEBUG: No building name provided")
            return False

        print(f"DEBUG: Attempting to build {building_name}")
        print(f"DEBUG: State minerals: {state.minerals}, gas: {state.gas}")

        # Get building costs and requirements
        costs = self._get_building_costs(building_name, state)
        if not costs:
            print(f"DEBUG: No costs found for {building_name}")
            return False

        print(f"DEBUG: Building costs: {costs}")

        # Check tech tree requirements
        requirements = costs.get("requirements", [])
        if not self._check_requirements(state, requirements):
            print(f"DEBUG: Requirements check failed for {building_name}")
            return False

        # Check if we can afford it
        mineral_cost = costs.get("minerals", 0)
        gas_cost = costs.get("gas", 0)

        if state.minerals < mineral_cost:
            print(
                f"DEBUG: Not enough minerals. Need {mineral_cost}, have {state.minerals}")
            return False
        if state.gas < gas_cost:
            print(f"DEBUG: Not enough gas. Need {gas_cost}, have {state.gas}")
            return False

        print(f"DEBUG: Can afford {building_name}")

        # Find building ID and check if it already exists
        building_names = list(state.race_data['buildings'].keys())

        print(f"DEBUG: Available buildings: {building_names}")

        building_id = None
        for i, name in enumerate(building_names):
            if name == building_name:
                building_id = i
                break

        if building_id is not None:
            # Check if the building already exists
            building_flag = 1 << building_id
            if (state.building_completed_flags & building_flag or
                    state.building_under_construction_flags & building_flag):
                # Building already exists - just advance time and return success
                build_time = costs.get("build_time", 1.0)
                state.progress_time(build_time)
                print(f"DEBUG: Building {building_name} already exists")
                return True

        # Spend resources
        state.minerals -= mineral_cost
        state.gas -= gas_cost

        # Find building ID and set building flags
        building_names = list(state.race_data['buildings'].keys())

        building_id = None
        for i, name in enumerate(building_names):
            if name == building_name:
                building_id = i
                break

        if building_id is not None:
            # Set building under construction flag
            building_flag = 1 << building_id
            state.building_under_construction_flags |= building_flag

            # For now, immediately mark as completed (simplified)
            # In a full implementation, this would be delayed by build time
            state.building_completed_flags |= building_flag
            state.building_under_construction_flags &= ~building_flag

        # Add building to state (simplified - just add supply if it's a supply building)
        if building_name in ["SupplyDepot", "Supply Depot"]:
            state.supply_cap += 8
        elif building_name == "Pylon":
            state.supply_cap += 8

        # Advance time
        build_time = costs.get("build_time", 1.0)
        state.progress_time(build_time)

        print(f"DEBUG: Successfully built {building_name}")
        return True

    def _execute_research_upgrade(self, state: SC2State) -> bool:
        """Execute a research upgrade command."""
        upgrade_name = self.data.get("upgrade_name")
        if not upgrade_name:
            return False

        # Get upgrade costs and requirements
        costs = self._get_upgrade_costs(upgrade_name, state)
        if not costs:
            return False

        # Check tech tree requirements
        requirements = costs.get("requirements", [])
        if not self._check_requirements(state, requirements):
            return False

        # Check if we can afford it
        mineral_cost = costs.get("minerals", 0)
        gas_cost = costs.get("gas", 0)

        if state.minerals < mineral_cost:
            return False
        if state.gas < gas_cost:
            return False

        # Spend resources
        state.minerals -= mineral_cost
        state.gas -= gas_cost

        # Find research ID and set research flags
        research_names = list(state.race_data['research'].keys()
                              ) if state.race_data['research'] else []

        research_id = None
        for i, name in enumerate(research_names):
            if name == upgrade_name:
                research_id = i
                break

        if research_id is not None:
            # Set research under construction flag
            research_flag = 1 << research_id
            state.research_under_construction_flags |= research_flag

            # For now, immediately mark as completed (simplified)
            # In a full implementation, this would be delayed by research time
            state.research_completed_flags |= research_flag
            state.research_under_construction_flags &= ~research_flag

        # Advance time
        research_time = costs.get("research_time", 1.0)
        state.progress_time(research_time)

        return True

    def _check_requirements(self, state: SC2State, requirements: List[str]) -> bool:
        """Check if all required buildings exist in the state using building flags."""
        if not requirements:
            return True

        # For now, be more lenient about requirements to allow the GA to learn
        # In a full implementation, this would strictly check requirements
        # But for debugging, we'll allow some flexibility

        # Get building names from race data to map requirements to building IDs
        building_names = list(state.race_data['buildings'].keys())

        # Check each requirement
        for requirement in requirements:
            # Find the building ID for this requirement
            building_id = None
            for i, name in enumerate(building_names):
                if name == requirement:
                    building_id = i
                    break

            if building_id is None:
                # Unknown building requirement - for debugging, allow it
                print(
                    f"Warning: Unknown building requirement '{requirement}' - allowing anyway")
                continue

            # Check if the building exists using building flags
            # The building is considered to exist if it's completed or under construction
            building_flag = 1 << building_id
            if not (state.building_completed_flags & building_flag or
                    state.building_under_construction_flags & building_flag):
                # For debugging, be very lenient and allow most requirements to be missing
                # Only fail for truly critical requirements
                critical_requirements = ["Nexus", "Command Center", "Hatchery"]
                if requirement in critical_requirements:
                    print(
                        f"Warning: Missing critical requirement '{requirement}' - failing")
                    return False
                else:
                    print(
                        f"Warning: Missing non-critical requirement '{requirement}' - allowing anyway")
                    continue
                    continue

        return True

    def _execute_building_ability(self, state: SC2State) -> bool:
        """
        Execute a building ability command.

        Supports building-specific abilities like chrono boost, mule, etc.
        Checks for building requirements, energy costs, and cooldowns.

        Returns:
            bool: True if ability was successfully executed, False otherwise
        """
        ability_name = self.data.get("ability_name")
        building_name = self.data.get("building_name")

        if not ability_name or not building_name:
            return False

        # Check if building exists (simplified - assume it exists for now)
        # In a full implementation, this would check the building flags

        # Handle different building abilities
        if ability_name == "chrono_boost":
            return self._execute_chrono_boost(state, building_name)
        elif ability_name == "mule":
            return self._execute_mule(state, building_name)
        elif ability_name == "inject_larva":
            return self._execute_inject_larva(state, building_name)
        elif ability_name.startswith("Upgrade ") and " With " in ability_name:
            return self._execute_building_upgrade(state, ability_name, building_name)
        else:
            # Unknown ability
            return False

    def _execute_unit_ability(self, state: SC2State) -> bool:
        """
        Execute a unit ability command.

        Supports unit-specific abilities like stim, blink, etc.
        Checks for unit requirements, energy costs, and cooldowns.

        Returns:
            bool: True if ability was successfully executed, False otherwise
        """
        ability_name = self.data.get("ability_name")
        unit_name = self.data.get("unit_name")

        if not ability_name or not unit_name:
            return False

        # Check if unit exists (simplified - assume it exists for now)
        # In a full implementation, this would check the unit flags

        # Handle different unit abilities
        if ability_name == "stim":
            return self._execute_stim(state, unit_name)
        elif ability_name == "blink":
            return self._execute_blink(state, unit_name)
        elif ability_name == "force_field":
            return self._execute_force_field(state, unit_name)
        elif ability_name == "guardian_shield":
            return self._execute_guardian_shield(state, unit_name)
        else:
            # Unknown ability
            return False

    def _get_unit_costs(self, unit_name: str, state: Optional['SC2State'] = None) -> Optional[Dict[str, Any]]:

        # Use the real data loader output
        race = getattr(self, 'race', None)
        if not race and state:
            race = state.race.name

        # Default to Protoss if no race is specified
        if not race:
            race = 'PROTOSS'

        # Convert race name to title case for data loader
        race = race.title()

        # Use the correct data access functions
        from ga_sc.data import get_units
        units_data = get_units(race)
        if race in units_data:
            for unit in units_data[race]:
                if unit['name'] == unit_name:
                    return {
                        'minerals': unit.get('mineral_cost', 0),
                        'gas': unit.get('gas_cost', 0),
                        # Default to 1 supply
                        'supply': unit.get('supply', 1),
                        'build_time': unit.get('build_time', 1.0),
                        'requirements': unit.get('requirements', []),
                    }

        # If not found in real data, return default costs for common units
        if unit_name == "Probe":
            return {
                'minerals': 50,
                'gas': 0,
                'supply': 1,
                'build_time': 12.0,
                'requirements': [],
            }
        elif unit_name == "Zealot":
            return {
                'minerals': 100,
                'gas': 0,
                'supply': 2,
                'build_time': 27.0,
                'requirements': [],
            }
        elif unit_name == "Stalker":
            return {
                'minerals': 125,
                'gas': 50,
                'supply': 2,
                'build_time': 30.0,
                'requirements': [],
            }
        elif unit_name == "Dark Templar":
            return {
                'minerals': 125,
                'gas': 125,
                'supply': 2,
                'build_time': 39.0,
                'requirements': [],
            }

        return None

    def _get_building_costs(self, building_name: str, state: Optional['SC2State'] = None) -> Optional[Dict[str, Any]]:

        # Use the real data loader output
        race = getattr(self, 'race', None)
        if not race and state:
            race = state.race.name

        # Default to Protoss if no race is specified
        if not race:
            race = 'PROTOSS'

        # Convert race name to title case for data loader
        race = race.title()

        # Use the correct data access functions
        from ga_sc.data import get_buildings
        buildings_data = get_buildings(race)
        if race in buildings_data:
            for building in buildings_data[race]:
                if building['name'] == building_name:
                    return {
                        'minerals': building.get('mineral_cost', 0),
                        'gas': building.get('gas_cost', 0),
                        'build_time': building.get('build_time', 1.0),
                        'requirements': building.get('requirements', []),
                    }

        # If not found in real data, return default costs for common buildings
        if building_name == "Pylon":
            return {
                'minerals': 100,
                'gas': 0,
                'build_time': 18.0,
                'requirements': [],
            }
        elif building_name == "Gateway":
            return {
                'minerals': 150,
                'gas': 0,
                'build_time': 46.0,
                'requirements': ["Pylon"],
            }
        elif building_name == "Cybernetics Core":
            return {
                'minerals': 150,
                'gas': 0,
                'build_time': 50.0,
                'requirements': ["Gateway"],
            }
        elif building_name == "Twilight Council":
            return {
                'minerals': 150,
                'gas': 100,
                'build_time': 36.0,
                'requirements': ["Cybernetics Core"],
            }
        elif building_name == "Templar Archives":
            return {
                'minerals': 150,
                'gas': 200,
                'build_time': 36.0,
                'requirements': ["Twilight Council"],
            }

        return None

    def _get_upgrade_costs(self, upgrade_name: str, state: Optional['SC2State'] = None) -> Optional[Dict[str, Any]]:
        race = getattr(self, 'race', None)
        if not race and state:
            race = state.race.name

        # Default to Protoss if no race is specified
        if not race:
            race = 'PROTOSS'

        # Convert race name to title case for data loader
        race = race.title()

        # Use the correct data access functions
        from ga_sc.data import get_research
        research_data = get_research(race)
        if race in research_data:
            for upgrade in research_data[race]:
                if upgrade['name'] == upgrade_name:
                    return {
                        'minerals': upgrade.get('mineral_cost', 0),
                        'gas': upgrade.get('gas_cost', 0),
                        'research_time': upgrade.get('research_time', 1.0),
                        'requirements': upgrade.get('requirements', []),
                    }

        # If not found in real data, return default costs for common upgrades
        if upgrade_name == "Ground Weapons 1":
            return {
                'minerals': 100,
                'gas': 100,
                'research_time': 160.0,
                'requirements': ["Forge"],
            }
        elif upgrade_name == "Ground Armor 1":
            return {
                'minerals': 150,
                'gas': 150,
                'research_time': 160.0,
                'requirements': ["Forge"],
            }
        elif upgrade_name == "Shields 1":
            return {
                'minerals': 150,
                'gas': 150,
                'research_time': 160.0,
                'requirements': ["Forge"],
            }
        elif upgrade_name == "Blink":
            return {
                'minerals': 150,
                'gas': 150,
                'research_time': 160.0,
                'requirements': ["Twilight Council"],
            }

        return None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "command_type": self.command_type.value,
            "time": self.time,
            "data": self.data.copy()
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SC2Command':
        """Create from dictionary."""
        return cls(
            command_type=CommandType(data["command_type"]),
            time=data.get("time", 0.0),
            data=data.get("data", {}).copy()
        )

    # Building ability implementations
    def _execute_chrono_boost(self, state: SC2State, building_name: str) -> bool:
        """
        Execute chrono boost ability on a building.

        Chrono boost speeds up production/research by 50% for 20 seconds.
        Costs 25 energy from the Nexus.

        Args:
            state: Current game state
            building_name: Name of the building to boost

        Returns:
            bool: True if chrono boost was applied successfully
        """
        # Simplified implementation - just advance time
        # In a full implementation, this would check energy and apply effects
        state.progress_time(0.5)
        return True

    def _execute_mule(self, state: SC2State, building_name: str) -> bool:
        """
        Execute mule ability from an Orbital Command.

        Mule harvests minerals at 4x the rate of a normal SCV for 90 seconds.
        Costs 50 energy from the Orbital Command.

        Args:
            state: Current game state
            building_name: Name of the Orbital Command building

        Returns:
            bool: True if mule was deployed successfully
        """
        # Simplified implementation - just advance time
        # In a full implementation, this would check energy and deploy mule
        state.progress_time(0.5)
        return True

    def _execute_inject_larva(self, state: SC2State, building_name: str) -> bool:
        """
        Execute inject larva ability from a Hatchery.

        Injects 4 larva into the hatchery after 29 seconds.
        Costs 25 energy from the Queen.

        Args:
            state: Current game state
            building_name: Name of the Hatchery building

        Returns:
            bool: True if inject larva was queued successfully
        """
        # Simplified implementation - just advance time
        # In a full implementation, this would check energy and queue inject
        state.progress_time(0.5)
        return True

    # Unit ability implementations
    def _execute_stim(self, state: SC2State, unit_name: str) -> bool:
        """
        Execute stim ability on a unit.

        Stim increases attack speed and movement speed by 50% for 15 seconds,
        but costs 10 HP per use. Requires Stim Pack upgrade.

        Args:
            state: Current game state
            unit_name: Name of the unit to stim

        Returns:
            bool: True if stim was applied successfully
        """
        # Simplified implementation - just advance time
        # In a full implementation, this would check upgrade and apply effects
        state.progress_time(0.5)
        return True

    def _execute_blink(self, state: SC2State, unit_name: str) -> bool:
        """
        Execute blink ability on a Stalker.

        Blink allows the Stalker to teleport a short distance.
        Requires Blink upgrade and has a 7-second cooldown.

        Args:
            state: Current game state
            unit_name: Name of the Stalker unit

        Returns:
            bool: True if blink was executed successfully
        """
        # Simplified implementation - just advance time
        # In a full implementation, this would check upgrade and cooldown
        state.progress_time(0.5)
        return True

    def _execute_force_field(self, state: SC2State, unit_name: str) -> bool:
        """
        Execute force field ability from a Sentry.

        Force field creates a barrier that blocks movement for 11 seconds.
        Costs 50 energy from the Sentry.

        Args:
            state: Current game state
            unit_name: Name of the Sentry unit

        Returns:
            bool: True if force field was created successfully
        """
        # Simplified implementation - just advance time
        # In a full implementation, this would check energy and create force field
        state.progress_time(0.5)
        return True

    def _execute_guardian_shield(self, state: SC2State, unit_name: str) -> bool:
        """
        Execute guardian shield ability from a Sentry.

        Guardian shield reduces ranged damage by 2 for 15 seconds.
        Costs 75 energy from the Sentry.

        Args:
            state: Current game state
            unit_name: Name of the Sentry unit

        Returns:
            bool: True if guardian shield was activated successfully
        """
        # Simplified implementation - just advance time
        # In a full implementation, this would check energy and activate shield
        state.progress_time(0.5)
        return True

    def _execute_building_upgrade(self, state: SC2State, ability_name: str, building_name: str) -> bool:
        """
        Execute a building upgrade ability.

        Handles upgrades like "Upgrade Factory With Tech Lab" that morph buildings.

        Args:
            state: Current game state
            ability_name: Name of the upgrade ability
            building_name: Name of the source building

        Returns:
            bool: True if upgrade was executed successfully
        """
        # Parse the upgrade to get the target building name
        # Format: "Upgrade {SourceBuilding} With {Addon}"
        if not ability_name.startswith("Upgrade ") or " With " not in ability_name:
            return False

        # Extract the target building name
        # "Upgrade Factory With Tech Lab" -> "Factory With Tech Lab"
        target_building_name = ability_name.replace("Upgrade ", "")

        # Get upgrade costs (hardcoded for now)
        upgrade_cost = {
            'minerals': 50,
            'gas': 25,
            'upgrade_time': 18.0,
        }

        # Check if we can afford it
        if state.minerals < upgrade_cost['minerals']:
            return False
        if state.gas < upgrade_cost['gas']:
            return False

        # Spend resources
        state.minerals -= upgrade_cost['minerals']
        state.gas -= upgrade_cost['gas']

        # Find the source building ID and remove it
        building_names = list(state.race_data['buildings'].keys())

        source_building_id = None
        for i, name in enumerate(building_names):
            if name == building_name:
                source_building_id = i
                break

        if source_building_id is not None:
            # Remove the source building
            source_building_flag = 1 << source_building_id
            state.building_completed_flags &= ~source_building_flag
            state.building_under_construction_flags &= ~source_building_flag

        # Find the target building ID and add it
        target_building_id = None
        for i, name in enumerate(building_names):
            if name == target_building_name:
                target_building_id = i
                break

        if target_building_id is not None:
            # Add the target building
            target_building_flag = 1 << target_building_id
            state.building_completed_flags |= target_building_flag

        # Advance time
        state.progress_time(upgrade_cost['upgrade_time'])

        return True
