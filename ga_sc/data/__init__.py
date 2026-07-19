"""
Data package for StarCraft 2 game information.

This package contains XML data files from SCFusion for StarCraft 2 units, buildings,
and other game-related information organized by race.
"""

import xml.etree.ElementTree as ET
import os
from typing import Dict, List, Optional, Any
from pathlib import Path


class SC2DataLoader:
    """Loader for StarCraft 2 game data from SCFusion XML files."""

    def __init__(self, data_dir: Optional[str] = None):
        """
        Initialize the data loader.

        Args:
            data_dir: Directory containing data files (defaults to package directory)
        """
        if data_dir is None:
            data_dir = os.path.dirname(__file__)

        self.data_dir = Path(data_dir)
        self._xml_data: Optional[ET.Element] = None
        self._units_cache: Optional[Dict] = None
        self._buildings_cache: Optional[Dict] = None
        self._research_cache: Optional[Dict] = None

    def _load_xml_file(self, filename: str = 'StarCraft.xml') -> Optional[ET.Element]:
        """Load an XML file from the data directory."""
        file_path = self.data_dir / filename
        try:
            tree = ET.parse(file_path)
            return tree.getroot()
        except FileNotFoundError:
            print(f"Warning: Data file not found: {file_path}")
            return None
        except ET.ParseError as e:
            print(f"Warning: Invalid XML in {file_path}: {e}")
            return None

    def _get_xml_data(self) -> Optional[ET.Element]:
        """Get the XML data, loading it if necessary."""
        if self._xml_data is None:
            self._xml_data = self._load_xml_file()
        return self._xml_data

    def _get_default_supply_cost(self, unit_name: str) -> int:
        """Get default supply cost for a unit based on StarCraft 2 game data."""
        # Default supply costs for common units
        supply_costs = {
            # Terran units
            'SCV': 1,
            'Marine': 1,
            'Marauder': 2,
            'Reaper': 1,
            'Ghost': 2,
            'Hellion': 2,
            'Hellbat': 2,
            'Widow Mine': 2,
            'Siege Tank': 3,
            'Cyclone': 3,
            'Thor': 6,
            'Viking': 2,
            'Medivac': 2,
            'Liberator': 3,
            'Raven': 2,
            'Banshee': 3,
            'Battlecruiser': 6,

            # Protoss units
            'Probe': 1,
            'Zealot': 2,
            'Stalker': 2,
            'Sentry': 2,
            'Observer': 1,
            'Immortal': 4,
            'Colossus': 6,
            'Disruptor': 4,
            'Adept': 2,
            'High Templar': 2,
            'Dark Templar': 2,
            'Archon': 4,
            'Carrier': 6,
            'Tempest': 4,
            'Phoenix': 2,
            'Void Ray': 4,

            # Zerg units
            'Drone': 1,
            'Zergling': 1,
            'Baneling': 1,
            'Roach': 2,
            'Hydralisk': 2,
            'Lurker': 3,
            'Infestor': 2,
            'Swarm Host': 3,
            'Ultralisk': 6,
            'Brood Lord': 4,
            'Corruptor': 2,
            'Mutalisk': 2,
            'Viper': 3,
        }
        return supply_costs.get(unit_name, 1)  # Default to 1 if not found

    def _extract_units_from_race(self, race_element: ET.Element) -> List[Dict[str, Any]]:
        """Extract unit data from a race element."""
        units = []
        for command in race_element.findall(".//Command[@category='BuildUnit']"):
            name = None
            mineral_cost = 0
            gas_cost = 0
            supply = 0
            build_time = 0.0
            requirements = []
            game_start_count = 0
            for child in command:
                if child.tag == 'Name':
                    name = child.text.replace(
                        'Build ', '').strip() if child.text else None
                    # Clean up unit names (remove "At Gateway" etc.)
                    if name and ' At ' in name:
                        name = name.split(' At ')[0]
                    # Remove "At" suffix if it exists
                    if name and name.endswith(' At'):
                        name = name[:-3]
                elif child.tag == 'MineralCost':
                    mineral_cost = int(child.text)
                elif child.tag == 'GasCost':
                    gas_cost = int(child.text)
                elif child.tag == 'UnitComplete':
                    build_time = float(child.attrib.get('time', 0.0))
                elif child.tag == 'BuildingRequirement':
                    requirements.append(child.text)
                elif child.tag == 'GameStartCount':
                    game_start_count = int(child.text)
            if name:
                # Get default supply cost if not specified in XML
                if supply == 0:
                    supply = self._get_default_supply_cost(name)
                units.append({
                    'name': name,
                    'mineral_cost': mineral_cost,
                    'gas_cost': gas_cost,
                    'supply': supply,
                    'build_time': build_time,
                    'requirements': requirements,
                    'game_start_count': game_start_count
                })
        return units

    def _extract_buildings_from_race(self, race_element: ET.Element) -> List[Dict[str, Any]]:
        """Extract building data from a race element."""
        buildings = []
        for command in race_element.findall(".//Command[@category='BuildBuilding']"):
            name = None
            mineral_cost = 0
            gas_cost = 0
            build_time = 0.0
            requirements = []
            game_start_count = 0
            for child in command:
                if child.tag == 'Name':
                    name = child.text.replace(
                        'Build ', '').strip() if child.text else None
                    # Clean up building names (remove "At Gateway" etc.)
                    if name and ' At ' in name:
                        name = name.split(' At ')[0]
                    # Remove "At" suffix if it exists
                    if name and name.endswith(' At'):
                        name = name[:-3]
                elif child.tag == 'MineralCost':
                    mineral_cost = int(child.text)
                elif child.tag == 'GasCost':
                    gas_cost = int(child.text)
                elif child.tag == 'BuildingComplete':
                    build_time = float(child.attrib.get('time', 0.0))
                elif child.tag == 'BuildingRequirement':
                    requirements.append(child.text)
                elif child.tag == 'GameStartCount':
                    game_start_count = int(child.text)
            if name:
                buildings.append({
                    'name': name,
                    'mineral_cost': mineral_cost,
                    'gas_cost': gas_cost,
                    'build_time': build_time,
                    'requirements': requirements,
                    'game_start_count': game_start_count
                })
        return buildings

    def _extract_research_from_race(self, race_element: ET.Element) -> List[Dict[str, Any]]:
        """Extract research data from a race element."""
        research = []
        for command in race_element.findall(".//Command[@category='Research']"):
            name = None
            mineral_cost = 0
            gas_cost = 0
            research_time = 0.0
            requirements = []
            for child in command:
                if child.tag == 'Name':
                    name = child.text.replace(
                        'Research ', '').strip() if child.text else None
                elif child.tag == 'MineralCost':
                    mineral_cost = int(child.text)
                elif child.tag == 'GasCost':
                    gas_cost = int(child.text)
                elif child.tag == 'ResearchComplete':
                    research_time = float(child.attrib.get('time', 0.0))
                elif child.tag == 'BuildingRequirement':
                    requirements.append(child.text)
            if name:
                research.append({
                    'name': name,
                    'mineral_cost': mineral_cost,
                    'gas_cost': gas_cost,
                    'research_time': research_time,
                    'requirements': requirements
                })
        return research

    def get_units(self, race: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get unit data for specified race.

        Args:
            race: Race (Protoss, Terran, Zerg) or None for all races

        Returns:
            Dictionary of units organized by race
        """
        if self._units_cache is None:
            self._units_cache = {}
            xml_data = self._get_xml_data()

            if xml_data is None:
                return {}  # Return empty dict if no data

            for race_element in xml_data.findall('.//Race'):
                race_name_element = race_element.find('Name')
                if race_name_element is not None and race_name_element.text:
                    race_name = race_name_element.text
                    units = self._extract_units_from_race(race_element)
                    self._units_cache[race_name] = units

        if race is None:
            return self._units_cache

        return {race: self._units_cache.get(race, [])}

    def get_buildings(self, race: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get building data for specified race.

        Args:
            race: Race (Protoss, Terran, Zerg) or None for all races

        Returns:
            Dictionary of buildings organized by race
        """
        if self._buildings_cache is None:
            self._buildings_cache = {}
            xml_data = self._get_xml_data()

            if xml_data is None:
                return {}  # Return empty dict if no data

            for race_element in xml_data.findall('.//Race'):
                race_name_element = race_element.find('Name')
                if race_name_element is not None and race_name_element.text:
                    race_name = race_name_element.text
                    buildings = self._extract_buildings_from_race(race_element)
                    self._buildings_cache[race_name] = buildings

        if race is None:
            return self._buildings_cache

        return {race: self._buildings_cache.get(race, [])}

    def get_research(self, race: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get research data for specified race.

        Args:
            race: Race (Protoss, Terran, Zerg) or None for all races

        Returns:
            Dictionary of research organized by race
        """
        if self._research_cache is None:
            self._research_cache = {}
            xml_data = self._get_xml_data()

            if xml_data is None:
                return {}  # Return empty dict if no data

            for race_element in xml_data.findall('.//Race'):
                race_name_element = race_element.find('Name')
                if race_name_element is not None and race_name_element.text:
                    race_name = race_name_element.text
                    research = self._extract_research_from_race(race_element)
                    self._research_cache[race_name] = research

        if race is None:
            return self._research_cache

        return {race: self._research_cache.get(race, [])}

    def get_unit_list(self, race: str) -> List[str]:
        """
        Get a simple list of units for a specific race.

        Args:
            race: Race

        Returns:
            List of unit names
        """
        units_data = self.get_units(race)
        race_units = units_data.get(race, [])
        return [unit['name'] for unit in race_units]

    def get_building_list(self, race: str) -> List[str]:
        """
        Get a simple list of buildings for a specific race.

        Args:
            race: Race

        Returns:
            List of building names
        """
        buildings_data = self.get_buildings(race)
        race_buildings = buildings_data.get(race, [])
        return [building['name'] for building in race_buildings]

    def get_research_list(self, race: str) -> List[str]:
        """
        Get a simple list of research for a specific race.

        Args:
            race: Race

        Returns:
            List of research names
        """
        research_data = self.get_research(race)
        race_research = research_data.get(race, [])
        return [research['name'] for research in race_research]

    def get_available_races(self) -> List[str]:
        """Get list of available races."""
        if self._units_cache is None:
            self.get_units()  # This will populate the cache
        return list(self._units_cache.keys())

    def get_game_info(self) -> Dict:
        """Get general game information from the XML."""
        xml_data = self._get_xml_data()
        info = {}

        if xml_data is None:
            return info  # Return empty dict if no data

        # Extract game description
        desc_element = xml_data.find('GameShortDescription')
        if desc_element is not None and desc_element.text:
            info['short_description'] = desc_element.text

        long_desc_element = xml_data.find('GameLongDescription')
        if long_desc_element is not None and long_desc_element.text:
            info['long_description'] = long_desc_element.text

        # Extract version info
        version_element = xml_data.find('MinVersion')
        if version_element is not None and version_element.text:
            info['min_version'] = version_element.text

        # Extract XML version
        xml_version_element = xml_data.find('XMLFileVersion')
        if xml_version_element is not None and xml_version_element.text:
            info['xml_version'] = xml_version_element.text

        return info


# Global instance for easy access
_data_loader = SC2DataLoader()


def get_units(race: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
    """Get unit data using the global data loader."""
    return _data_loader.get_units(race)


def get_buildings(race: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
    """Get building data using the global data loader."""
    return _data_loader.get_buildings(race)


def get_research(race: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
    """Get research data using the global data loader."""
    return _data_loader.get_research(race)


def get_unit_list(race: str) -> List[str]:
    """Get unit list using the global data loader."""
    return _data_loader.get_unit_list(race)


def get_building_list(race: str) -> List[str]:
    """Get building list using the global data loader."""
    return _data_loader.get_building_list(race)


def get_research_list(race: str) -> List[str]:
    """Get research list using the global data loader."""
    return _data_loader.get_research_list(race)


def get_available_races() -> List[str]:
    """Get available races using the global data loader."""
    return _data_loader.get_available_races()


def get_game_info() -> Dict:
    """Get game information using the global data loader."""
    return _data_loader.get_game_info()


# Export the main classes and functions
__all__ = [
    'SC2DataLoader',
    'get_units',
    'get_buildings',
    'get_research',
    'get_unit_list',
    'get_building_list',
    'get_research_list',
    'get_available_races',
    'get_game_info'
]
