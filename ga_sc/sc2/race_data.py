"""
Comprehensive race data for StarCraft 2 races.
Contains detailed unit and building information with tech tree dependencies.
"""

from typing import Dict, List, Any
from .race_types import RaceType


# Comprehensive Protoss unit data
PROTOSS_UNITS = {
    "Probe": {
        "name": "Probe",
        "race": "Protoss",
        "mineral_cost": 50,
        "gas_cost": 0,
        "build_time": 12.0,
        "supply_cost": 1,
        "hp": 20,
        "armor": 0,
        "damage": 5,
        "range": 1.0,
        "speed": 2.25,
        "requirements": ["Nexus"],
        "abilities": ["Gather", "Build"],
        "is_worker": True,
        "description": "Protoss worker unit",
        "game_start_count": 12,
        "mineral_income_rate": 0.9
    },
    "Zealot": {
        "name": "Zealot",
        "race": "Protoss",
        "mineral_cost": 100,
        "gas_cost": 0,
        "build_time": 27.0,
        "supply_cost": 2,
        "hp": 100,
        "armor": 1,
        "damage": 16,
        "range": 1.0,
        "speed": 2.25,
        "requirements": ["Gateway"],
        "abilities": ["Charge"],
        "is_worker": False,
        "description": "Protoss melee combat unit"
    },
    "Stalker": {
        "name": "Stalker",
        "race": "Protoss",
        "mineral_cost": 125,
        "gas_cost": 50,
        "build_time": 30.0,
        "supply_cost": 2,
        "hp": 80,
        "armor": 1,
        "damage": 13,
        "range": 6.0,
        "speed": 2.95,
        "requirements": ["Gateway", "CyberneticsCore"],
        "abilities": ["Blink"],
        "is_worker": False,
        "description": "Protoss ranged combat unit with blink ability"
    },
    "Adept": {
        "name": "Adept",
        "race": "Protoss",
        "mineral_cost": 100,
        "gas_cost": 25,
        "build_time": 27.0,
        "supply_cost": 2,
        "hp": 70,
        "armor": 1,
        "damage": 12,
        "range": 4.0,
        "speed": 2.25,
        "requirements": ["Gateway", "CyberneticsCore"],
        "abilities": ["PsionicTransfer"],
        "is_worker": False,
        "description": "Protoss versatile combat unit"
    },
    "Sentry": {
        "name": "Sentry",
        "race": "Protoss",
        "mineral_cost": 50,
        "gas_cost": 100,
        "build_time": 26.0,
        "supply_cost": 2,
        "hp": 40,
        "armor": 1,
        "damage": 6,
        "range": 5.0,
        "speed": 2.25,
        "requirements": ["Gateway", "CyberneticsCore"],
        "abilities": ["ForceField", "GuardianShield", "Hallucination"],
        "is_worker": False,
        "description": "Protoss support unit with energy abilities"
    },
    "Observer": {
        "name": "Observer",
        "race": "Protoss",
        "mineral_cost": 25,
        "gas_cost": 75,
        "build_time": 21.0,
        "supply_cost": 1,
        "hp": 40,
        "armor": 0,
        "damage": 0,
        "range": 0.0,
        "speed": 2.25,
        "requirements": ["RoboticsFacility"],
        "abilities": ["Cloak", "Detect"],
        "is_worker": False,
        "description": "Protoss detection and scouting unit"
    },
    "Immortal": {
        "name": "Immortal",
        "race": "Protoss",
        "mineral_cost": 275,
        "gas_cost": 100,
        "build_time": 39.0,
        "supply_cost": 4,
        "hp": 200,
        "armor": 1,
        "damage": 20,
        "range": 6.0,
        "speed": 2.25,
        "requirements": ["RoboticsFacility"],
        "abilities": ["HardenedShields"],
        "is_worker": False,
        "description": "Protoss heavy assault unit"
    },
    "Colossus": {
        "name": "Colossus",
        "race": "Protoss",
        "mineral_cost": 300,
        "gas_cost": 200,
        "build_time": 54.0,
        "supply_cost": 6,
        "hp": 200,
        "armor": 1,
        "damage": 15,
        "range": 9.0,
        "speed": 2.25,
        "requirements": ["RoboticsFacility", "RoboticsBay"],
        "abilities": ["ThermalLance"],
        "is_worker": False,
        "description": "Protoss massive ground unit with area damage"
    },
    "HighTemplar": {
        "name": "HighTemplar",
        "race": "Protoss",
        "mineral_cost": 50,
        "gas_cost": 150,
        "build_time": 39.0,
        "supply_cost": 2,
        "hp": 40,
        "armor": 0,
        "damage": 0,
        "range": 0.0,
        "speed": 2.25,
        "requirements": ["Gateway", "TemplarArchives"],
        "abilities": ["PsionicStorm", "Feedback", "ArchonMerge"],
        "is_worker": False,
        "description": "Protoss psionic unit with powerful abilities"
    },
    "DarkTemplar": {
        "name": "DarkTemplar",
        "race": "Protoss",
        "mineral_cost": 125,
        "gas_cost": 125,
        "build_time": 39.0,
        "supply_cost": 2,
        "hp": 80,
        "armor": 1,
        "damage": 45,
        "range": 1.0,
        "speed": 2.25,
        "requirements": ["Gateway", "DarkShrine"],
        "abilities": ["PermanentCloak", "ShadowStrike", "ArchonMerge"],
        "is_worker": False,
        "description": "Protoss stealth melee unit"
    },
    "Carrier": {
        "name": "Carrier",
        "race": "Protoss",
        "mineral_cost": 350,
        "gas_cost": 250,
        "build_time": 86.0,
        "supply_cost": 6,
        "hp": 300,
        "armor": 2,
        "damage": 8,
        "range": 8.0,
        "speed": 2.25,
        "requirements": ["Stargate", "FleetBeacon"],
        "abilities": ["Interceptors"],
        "is_worker": False,
        "description": "Protoss capital ship with interceptors"
    },
    "Tempest": {
        "name": "Tempest",
        "race": "Protoss",
        "mineral_cost": 250,
        "gas_cost": 175,
        "build_time": 43.0,
        "supply_cost": 4,
        "hp": 300,
        "armor": 2,
        "damage": 30,
        "range": 15.0,
        "speed": 2.25,
        "requirements": ["Stargate", "FleetBeacon"],
        "abilities": ["Disintegration"],
        "is_worker": False,
        "description": "Protoss long-range air unit"
    },
    "Phoenix": {
        "name": "Phoenix",
        "race": "Protoss",
        "mineral_cost": 150,
        "gas_cost": 100,
        "build_time": 25.0,
        "supply_cost": 2,
        "hp": 120,
        "armor": 0,
        "damage": 15,
        "range": 5.0,
        "speed": 3.5,
        "requirements": ["Stargate"],
        "abilities": ["GravitonBeam", "Overcharge"],
        "is_worker": False,
        "description": "Protoss fast air unit"
    },
    "VoidRay": {
        "name": "VoidRay",
        "race": "Protoss",
        "mineral_cost": 250,
        "gas_cost": 150,
        "build_time": 43.0,
        "supply_cost": 4,
        "hp": 150,
        "armor": 0,
        "damage": 6,
        "range": 6.0,
        "speed": 2.25,
        "requirements": ["Stargate"],
        "abilities": ["PrismaticBeam"],
        "is_worker": False,
        "description": "Protoss air unit with prismatic beam"
    }
}

# Comprehensive Protoss building data
PROTOSS_BUILDINGS = {
    "Nexus": {
        "name": "Nexus",
        "race": "Protoss",
        "mineral_cost": 400,
        "gas_cost": 0,
        "build_time": 71.0,
        "hp": 1000,
        "armor": 1,
        "requirements": [],
        "can_produce": ["Probe"],
        "can_research": [],
        "description": "Protoss command center",
        "game_start_count": 1,
        "provided_supply": 15
    },
    "Pylon": {
        "name": "Pylon",
        "race": "Protoss",
        "mineral_cost": 100,
        "gas_cost": 0,
        "build_time": 18.0,
        "hp": 200,
        "armor": 0,
        "requirements": [],
        "can_produce": [],
        "can_research": [],
        "description": "Protoss power and supply building",
        "game_start_count": 1,
        "provided_supply": 8
    },
    "Gateway": {
        "name": "Gateway",
        "race": "Protoss",
        "mineral_cost": 150,
        "gas_cost": 0,
        "build_time": 46.0,
        "hp": 500,
        "armor": 1,
        "requirements": ["Pylon"],
        "can_produce": ["Zealot", "Stalker", "Adept", "Sentry", "HighTemplar", "DarkTemplar"],
        "can_research": ["WarpGate"],
        "description": "Protoss basic military building",
        "game_start_count": 1,
        "provided_supply": 0
    },
    "Forge": {
        "name": "Forge",
        "race": "Protoss",
        "mineral_cost": 150,
        "gas_cost": 0,
        "build_time": 32.0,
        "hp": 400,
        "armor": 1,
        "requirements": ["Pylon"],
        "can_produce": [],
        "can_research": ["GroundWeapons", "GroundArmor", "Shields"],
        "description": "Protoss upgrade building"
    },
    "CyberneticsCore": {
        "name": "CyberneticsCore",
        "race": "Protoss",
        "mineral_cost": 150,
        "gas_cost": 0,
        "build_time": 50.0,
        "hp": 500,
        "armor": 1,
        "requirements": ["Gateway"],
        "can_produce": [],
        "can_research": ["AirWeapons", "AirArmor"],
        "description": "Protoss tech building",
        "game_start_count": 1,
        "provided_supply": 0
    },
    "RoboticsFacility": {
        "name": "RoboticsFacility",
        "race": "Protoss",
        "mineral_cost": 200,
        "gas_cost": 100,
        "build_time": 46.0,
        "hp": 500,
        "armor": 1,
        "requirements": ["CyberneticsCore"],
        "can_produce": ["Observer", "Immortal", "Colossus"],
        "can_research": ["ExtendedThermalLance"],
        "description": "Protoss robotics building"
    },
    "Stargate": {
        "name": "Stargate",
        "race": "Protoss",
        "mineral_cost": 150,
        "gas_cost": 150,
        "build_time": 43.0,
        "hp": 500,
        "armor": 1,
        "requirements": ["CyberneticsCore"],
        "can_produce": ["Phoenix", "VoidRay", "Carrier", "Tempest"],
        "can_research": ["FleetBeacon"],
        "description": "Protoss air unit building"
    },
    "TemplarArchives": {
        "name": "TemplarArchives",
        "race": "Protoss",
        "mineral_cost": 150,
        "gas_cost": 200,
        "build_time": 36.0,
        "hp": 500,
        "armor": 1,
        "requirements": ["TwilightCouncil"],
        "can_produce": [],
        "can_research": ["PsionicStorm", "KhaydarinAmulet"],
        "description": "Protoss templar research building"
    },
    "DarkShrine": {
        "name": "DarkShrine",
        "race": "Protoss",
        "mineral_cost": 150,
        "gas_cost": 150,
        "build_time": 71.0,
        "hp": 500,
        "armor": 1,
        "requirements": ["TwilightCouncil"],
        "can_produce": [],
        "can_research": ["ShadowStrike"],
        "description": "Protoss dark templar building"
    },
    "TwilightCouncil": {
        "name": "TwilightCouncil",
        "race": "Protoss",
        "mineral_cost": 150,
        "gas_cost": 100,
        "build_time": 36.0,
        "hp": 500,
        "armor": 1,
        "requirements": ["CyberneticsCore"],
        "can_produce": [],
        "can_research": ["Charge", "Blink", "ThermalLance"],
        "description": "Protoss advanced tech building"
    },
    "RoboticsBay": {
        "name": "RoboticsBay",
        "race": "Protoss",
        "mineral_cost": 150,
        "gas_cost": 150,
        "build_time": 46.0,
        "hp": 500,
        "armor": 1,
        "requirements": ["RoboticsFacility"],
        "can_produce": [],
        "can_research": ["ExtendedThermalLance"],
        "description": "Protoss robotics upgrade building"
    },
    "FleetBeacon": {
        "name": "FleetBeacon",
        "race": "Protoss",
        "mineral_cost": 300,
        "gas_cost": 200,
        "build_time": 43.0,
        "hp": 500,
        "armor": 1,
        "requirements": ["Stargate"],
        "can_produce": [],
        "can_research": ["GravitonCatapult", "AnionPulseCrystals"],
        "description": "Protoss fleet upgrade building"
    }
}

# Race-specific mechanics
PROTOSS_MECHANICS = {
    "chrono_boost": {
        "description": "Nexus ability that speeds up production and research",
        "energy_cost": 25,
        "cooldown": 0,
        "effect": "50% faster production/research for 20 seconds"
    },
    "warp_gate": {
        "description": "Gateway can be converted to Warp Gate for instant unit production",
        "research_time": 160.0,
        "effect": "Units can be warped in anywhere with power"
    },
    "shield_battery": {
        "description": "Building that can restore shields",
        "energy_cost": 100,
        "effect": "Restores 100 shield points"
    }
}

# Tech tree dependencies for Protoss
PROTOSS_TECH_TREE = {
    "Gateway": ["Pylon"],
    "Forge": ["Pylon"],
    "CyberneticsCore": ["Gateway"],
    "TwilightCouncil": ["CyberneticsCore"],
    "TemplarArchives": ["TwilightCouncil"],
    "DarkShrine": ["TwilightCouncil"],
    "RoboticsFacility": ["CyberneticsCore"],
    "RoboticsBay": ["RoboticsFacility"],
    "Stargate": ["CyberneticsCore"],
    "FleetBeacon": ["Stargate"],
    "Zealot": ["Gateway"],
    "Stalker": ["Gateway", "CyberneticsCore"],
    "Adept": ["Gateway", "CyberneticsCore"],
    "Sentry": ["Gateway", "CyberneticsCore"],
    "HighTemplar": ["Gateway", "TemplarArchives"],
    "DarkTemplar": ["Gateway", "DarkShrine"],
    "Observer": ["RoboticsFacility"],
    "Immortal": ["RoboticsFacility"],
    "Colossus": ["RoboticsFacility", "RoboticsBay"],
    "Phoenix": ["Stargate"],
    "VoidRay": ["Stargate"],
    "Carrier": ["Stargate", "FleetBeacon"],
    "Tempest": ["Stargate", "FleetBeacon"]
}

# Terran and Zerg data would follow the same pattern...
# For brevity, I'll include just the basic structure for now

TERRAN_UNITS = {
    "SCV": {
        "name": "SCV",
        "race": "Terran",
        "mineral_cost": 50,
        "gas_cost": 0,
        "build_time": 12.0,
        "supply_cost": 1,
        "hp": 45,
        "armor": 0,
        "damage": 5,
        "range": 1.0,
        "speed": 2.25,
        "requirements": ["CommandCenter"],
        "abilities": ["Gather", "Build", "Repair"],
        "is_worker": True,
        "description": "Terran worker unit"
    }
}

TERRAN_BUILDINGS = {
    "CommandCenter": {
        "name": "CommandCenter",
        "race": "Terran",
        "mineral_cost": 400,
        "gas_cost": 0,
        "build_time": 71.0,
        "hp": 1500,
        "armor": 1,
        "requirements": [],
        "can_produce": ["SCV"],
        "can_research": [],
        "description": "Terran command center",
        "game_start_count": 1,
        "provided_supply": 15
    },
    "SupplyDepot": {
        "name": "SupplyDepot",
        "race": "Terran",
        "mineral_cost": 100,
        "gas_cost": 0,
        "build_time": 18.0,
        "hp": 500,
        "armor": 0,
        "requirements": [],
        "can_produce": [],
        "can_research": [],
        "description": "Terran supply building",
        "game_start_count": 1,
        "provided_supply": 8
    },
    "Barracks": {
        "name": "Barracks",
        "race": "Terran",
        "mineral_cost": 150,
        "gas_cost": 0,
        "build_time": 46.0,
        "hp": 1000,
        "armor": 1,
        "requirements": ["SupplyDepot"],
        "can_produce": ["Marine", "Marauder"],
        "can_research": ["CombatShield", "Stimpack", "ConcussiveShells"],
        "description": "Terran basic military building",
        "game_start_count": 1,
        "provided_supply": 0
    },
    "TechLab": {
        "name": "TechLab",
        "race": "Terran",
        "mineral_cost": 50,
        "gas_cost": 25,
        "build_time": 18.0,
        "hp": 400,
        "armor": 0,
        "requirements": ["Barracks"],
        "can_produce": [],
        "can_research": ["CombatShield", "Stimpack", "ConcussiveShells"],
        "description": "Terran tech building",
        "game_start_count": 1,
        "provided_supply": 0
    }
}

TERRAN_UNITS = {
    "SCV": {
        "name": "SCV",
        "race": "Terran",
        "mineral_cost": 50,
        "gas_cost": 0,
        "build_time": 12.0,
        "supply_cost": 1,
        "hp": 45,
        "armor": 0,
        "damage": 5,
        "range": 1.0,
        "speed": 2.25,
        "requirements": ["CommandCenter"],
        "abilities": ["Gather", "Build"],
        "is_worker": True,
        "description": "Terran worker unit",
        "game_start_count": 12,
        "mineral_income_rate": 0.9
    },
    "Marine": {
        "name": "Marine",
        "race": "Terran",
        "mineral_cost": 50,
        "gas_cost": 0,
        "build_time": 18.0,
        "supply_cost": 1,
        "hp": 40,
        "armor": 0,
        "damage": 6,
        "range": 5.0,
        "speed": 2.25,
        "requirements": ["Barracks"],
        "abilities": ["Stimpack"],
        "is_worker": False,
        "description": "Terran basic infantry unit"
    },
    "Marauder": {
        "name": "Marauder",
        "race": "Terran",
        "mineral_cost": 100,
        "gas_cost": 25,
        "build_time": 21.0,
        "supply_cost": 2,
        "hp": 125,
        "armor": 1,
        "damage": 10,
        "range": 6.0,
        "speed": 2.25,
        "requirements": ["Barracks", "TechLab"],
        "abilities": ["Stimpack", "ConcussiveShells"],
        "is_worker": False,
        "description": "Terran heavy infantry unit"
    }
}

ZERG_UNITS = {
    "Drone": {
        "name": "Drone",
        "race": "Zerg",
        "mineral_cost": 50,
        "gas_cost": 0,
        "build_time": 12.0,
        "supply_cost": 1,
        "hp": 40,
        "armor": 0,
        "damage": 5,
        "range": 1.0,
        "speed": 2.25,
        "requirements": ["Hatchery"],
        "abilities": ["Gather", "Build"],
        "is_worker": True,
        "description": "Zerg worker unit",
        "game_start_count": 12,
        "mineral_income_rate": 0.9
    }
}

ZERG_BUILDINGS = {
    "Hatchery": {
        "name": "Hatchery",
        "race": "Zerg",
        "mineral_cost": 300,
        "gas_cost": 0,
        "build_time": 71.0,
        "hp": 1500,
        "armor": 1,
        "requirements": [],
        "can_produce": ["Drone", "Overlord", "Queen"],
        "can_research": [],
        "description": "Zerg command center",
        "game_start_count": 1,
        "provided_supply": 15
    },
    "Lair": {
        "name": "Lair",
        "race": "Zerg",
        "mineral_cost": 150,
        "gas_cost": 100,
        "build_time": 80.0,
        "hp": 2000,
        "armor": 1,
        "requirements": ["SpawningPool"],
        "can_produce": ["Drone", "Overlord", "Queen"],
        "can_research": [],
        "description": "Zerg advanced command center",
        "game_start_count": 1,
        "provided_supply": 15
    },
    "SpawningPool": {
        "name": "SpawningPool",
        "race": "Zerg",
        "mineral_cost": 200,
        "gas_cost": 0,
        "build_time": 46.0,
        "hp": 1000,
        "armor": 1,
        "requirements": [],
        "can_produce": [],
        "can_research": ["ZerglingSpeed", "ZerglingAttackSpeed"],
        "description": "Zerg basic military building",
        "game_start_count": 1,
        "provided_supply": 0
    },
    "EvolutionChamber": {
        "name": "EvolutionChamber",
        "race": "Zerg",
        "mineral_cost": 75,
        "gas_cost": 0,
        "build_time": 25.0,
        "hp": 750,
        "armor": 1,
        "requirements": ["SpawningPool"],
        "can_produce": [],
        "can_research": ["ZergMeleeWeapons", "ZergGroundArmor"],
        "description": "Zerg upgrade building",
        "game_start_count": 1,
        "provided_supply": 0
    },
    "RoachWarren": {
        "name": "RoachWarren",
        "race": "Zerg",
        "mineral_cost": 150,
        "gas_cost": 0,
        "build_time": 46.0,
        "hp": 1000,
        "armor": 1,
        "requirements": ["SpawningPool"],
        "can_produce": [],
        "can_research": ["GlialReconstitution", "TunnelingClaws"],
        "description": "Zerg roach production building",
        "game_start_count": 1,
        "provided_supply": 0
    }
}

# Race-specific mechanics for all races
RACE_MECHANICS = {
    "Protoss": PROTOSS_MECHANICS,
    "Terran": {
        "mule": {
            "description": "Orbital Command ability that provides mineral income",
            "energy_cost": 50,
            "effect": "Temporary worker that mines minerals quickly"
        },
        "stim": {
            "description": "Marine/Marauder ability that increases attack speed and damage",
            "hp_cost": 10,
            "effect": "50% faster attack speed and +1 damage for 11 seconds"
        }
    },
    "Zerg": {
        "larva": {
            "description": "Hatchery produces larva over time",
            "production_rate": "1 larva every 11 seconds",
            "max_larva": 3
        },
        "inject": {
            "description": "Queen ability that spawns 4 larva",
            "energy_cost": 25,
            "cooldown": 29.0,
            "effect": "Spawns 4 larva after 29 seconds"
        }
    }
}

# Complete race data mapping
RACE_DATA = {
    RaceType.PROTOSS: {
        "units": PROTOSS_UNITS,
        "buildings": PROTOSS_BUILDINGS,
        "mechanics": PROTOSS_MECHANICS,
        "tech_tree": PROTOSS_TECH_TREE
    },
    RaceType.TERRAN: {
        "units": TERRAN_UNITS,
        "buildings": TERRAN_BUILDINGS,
        "mechanics": RACE_MECHANICS["Terran"],
        "tech_tree": {}  # Would be populated with Terran tech tree
    },
    RaceType.ZERG: {
        "units": ZERG_UNITS,
        "buildings": ZERG_BUILDINGS,
        "mechanics": RACE_MECHANICS["Zerg"],
        "tech_tree": {}  # Would be populated with Zerg tech tree
    }
}
