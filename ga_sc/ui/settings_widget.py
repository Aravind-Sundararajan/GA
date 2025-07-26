"""
Settings widget for optimization configuration.
"""

from typing import Optional, Dict, Any
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QGroupBox,
    QSpinBox, QDoubleSpinBox, QComboBox, QLabel
)
from PySide6.QtCore import Qt

from .base_widget import BaseWidget
from ..GA.configuration import GAConfiguration
from ..resources import get_race_icon, get_race_small_icon


class SettingsWidget(BaseWidget):
    """
    Widget for configuring genetic algorithm optimization settings.
    """

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        # Remove the direct _setup_ui() call - let initialize() handle it

    def __repr__(self) -> str:
        return f"SettingsWidget()"

    def _setup_ui(self) -> None:
        """Set up the user interface."""
        # Population settings group
        population_group = QGroupBox("Population Settings")
        population_layout = QFormLayout(population_group)

        self.population_size_spin = QSpinBox()
        self.population_size_spin.setRange(10, 1000)
        self.population_size_spin.setValue(100)
        self.population_size_spin.setSuffix(" individuals")
        population_layout.addRow("Population Size:", self.population_size_spin)

        self.generations_spin = QSpinBox()
        self.generations_spin.setRange(10, 10000)
        self.generations_spin.setValue(100)
        self.generations_spin.setSuffix(" generations")
        population_layout.addRow("Generations:", self.generations_spin)

        self.elite_percentage_spin = QDoubleSpinBox()
        self.elite_percentage_spin.setRange(0.01, 0.5)
        self.elite_percentage_spin.setValue(0.1)
        self.elite_percentage_spin.setSuffix("%")
        self.elite_percentage_spin.setDecimals(2)
        population_layout.addRow(
            "Elite Percentage:", self.elite_percentage_spin)

        # Genetic operators group
        operators_group = QGroupBox("Genetic Operators")
        operators_layout = QFormLayout(operators_group)

        self.mutation_rate_spin = QDoubleSpinBox()
        self.mutation_rate_spin.setRange(0.0, 1.0)
        self.mutation_rate_spin.setValue(0.1)
        self.mutation_rate_spin.setSuffix("%")
        self.mutation_rate_spin.setDecimals(3)
        operators_layout.addRow("Mutation Rate:", self.mutation_rate_spin)

        self.crossover_rate_spin = QDoubleSpinBox()
        self.crossover_rate_spin.setRange(0.0, 1.0)
        self.crossover_rate_spin.setValue(0.8)
        self.crossover_rate_spin.setSuffix("%")
        self.crossover_rate_spin.setDecimals(3)
        operators_layout.addRow("Crossover Rate:", self.crossover_rate_spin)

        self.tournament_size_spin = QSpinBox()
        self.tournament_size_spin.setRange(2, 10)
        self.tournament_size_spin.setValue(3)
        operators_layout.addRow("Tournament Size:", self.tournament_size_spin)

        # Selection method
        self.selection_method_combo = QComboBox()
        self.selection_method_combo.addItems(
            ["tournament", "roulette", "rank"])
        operators_layout.addRow("Selection Method:",
                                self.selection_method_combo)

        # Crossover method
        self.crossover_method_combo = QComboBox()
        self.crossover_method_combo.addItems(
            ["single_point", "two_point", "uniform", "order_based"])
        operators_layout.addRow("Crossover Method:",
                                self.crossover_method_combo)

        # Mutation method
        self.mutation_method_combo = QComboBox()
        self.mutation_method_combo.addItems(
            ["random", "swap", "insert", "inversion"])
        operators_layout.addRow("Mutation Method:", self.mutation_method_combo)

        # Race selection group with icons
        race_group = QGroupBox("Race Selection")
        race_layout = QFormLayout(race_group)

        self.race_combo = QComboBox()
        self.race_combo.addItem("Protoss", "protoss")
        self.race_combo.addItem("Terran", "terran")
        self.race_combo.addItem("Zerg", "zerg")

        # Set icons for race combo box
        self.race_combo.setItemIcon(0, get_race_small_icon("protoss"))
        self.race_combo.setItemIcon(1, get_race_small_icon("terran"))
        self.race_combo.setItemIcon(2, get_race_small_icon("zerg"))

        race_layout.addRow("Race:", self.race_combo)

        # Add all groups to main layout
        self.main_layout.addWidget(population_group)
        self.main_layout.addWidget(operators_group)
        self.main_layout.addWidget(race_group)

    def get_settings(self) -> Dict[str, Any]:
        """Get current settings as a dictionary."""
        return {
            "population_size": self.population_size_spin.value(),
            "generations": self.generations_spin.value(),
            "elite_percentage": self.elite_percentage_spin.value() / 100.0,
            "mutation_rate": self.mutation_rate_spin.value() / 100.0,
            "crossover_rate": self.crossover_rate_spin.value() / 100.0,
            "tournament_size": self.tournament_size_spin.value(),
            "selection_method": self.selection_method_combo.currentText(),
            "crossover_method": self.crossover_method_combo.currentText(),
            "mutation_method": self.mutation_method_combo.currentText(),
            "race": self.race_combo.currentData()
        }

    def set_settings(self, settings: Dict[str, Any]) -> None:
        """Set settings from a dictionary."""
        if "population_size" in settings:
            self.population_size_spin.setValue(settings["population_size"])
        if "generations" in settings:
            self.generations_spin.setValue(settings["generations"])
        if "elite_percentage" in settings:
            self.elite_percentage_spin.setValue(
                settings["elite_percentage"] * 100.0)
        if "mutation_rate" in settings:
            self.mutation_rate_spin.setValue(settings["mutation_rate"] * 100.0)
        if "crossover_rate" in settings:
            self.crossover_rate_spin.setValue(
                settings["crossover_rate"] * 100.0)
        if "tournament_size" in settings:
            self.tournament_size_spin.setValue(settings["tournament_size"])
        if "selection_method" in settings:
            index = self.selection_method_combo.findText(
                settings["selection_method"])
            if index >= 0:
                self.selection_method_combo.setCurrentIndex(index)
        if "crossover_method" in settings:
            index = self.crossover_method_combo.findText(
                settings["crossover_method"])
            if index >= 0:
                self.crossover_method_combo.setCurrentIndex(index)
        if "mutation_method" in settings:
            index = self.mutation_method_combo.findText(
                settings["mutation_method"])
            if index >= 0:
                self.mutation_method_combo.setCurrentIndex(index)
        if "race" in settings:
            index = self.race_combo.findData(settings["race"])
            if index >= 0:
                self.race_combo.setCurrentIndex(index)

    def get_configuration(self) -> GAConfiguration:
        """Get a GAConfiguration object with current settings."""
        config = GAConfiguration()
        settings = self.get_settings()

        config.set_population_size(settings["population_size"])
        config.set_generations(settings["generations"])
        config.set_elite_percentage(settings["elite_percentage"])
        config.set_mutation_rate(settings["mutation_rate"])
        config.set_crossover_rate(settings["crossover_rate"])
        config.set_tournament_size(settings["tournament_size"])
        config.set_selection_method(settings["selection_method"])
        config.set_crossover_method(settings["crossover_method"])
        config.set_mutation_method(settings["mutation_method"])

        return config

    def clear(self) -> None:
        """Clear all settings to defaults."""
        self.population_size_spin.setValue(100)
        self.generations_spin.setValue(100)
        self.elite_percentage_spin.setValue(10.0)
        self.mutation_rate_spin.setValue(10.0)
        self.crossover_rate_spin.setValue(80.0)
        self.tournament_size_spin.setValue(3)
        self.selection_method_combo.setCurrentIndex(0)
        self.crossover_method_combo.setCurrentIndex(0)
        self.mutation_method_combo.setCurrentIndex(0)
        self.race_combo.setCurrentIndex(0)

    # Backward compatibility methods for old API
    def get_data(self) -> Dict[str, Any]:
        """
        Get the optimization settings data (backward compatibility).

        Returns:
            Dict[str, Any]: Dictionary containing:
                - general: Max time and max APM
                - scouting: Scouting worker configuration
                - ga_basic: Basic genetic algorithm parameters
                - ga_advanced: Advanced genetic algorithm parameters
                - constraints: Build order constraints
        """
        settings = self.get_settings()

        return {
            "general": {
                "max_time": getattr(self, '_max_time', 600),
                "max_apm": getattr(self, '_max_apm', 200)
            },
            "scouting": {
                "enable_scouting_worker": getattr(self, '_enable_scouting_worker', False),
                "scouting_worker_time": getattr(self, '_scouting_worker_time', 60),
                "scouting_worker_dies": getattr(self, '_scouting_worker_dies', False),
                "scouting_worker_returns": getattr(self, '_scouting_worker_returns', False)
            },
            "ga_basic": {
                "population_size": settings["population_size"],
                "generations": settings["generations"],
                "mutation_rate": settings["mutation_rate"],
                "crossover_rate": settings["crossover_rate"]
            },
            "ga_advanced": {
                "elite_size": settings["elite_percentage"],
                "selection_pressure": getattr(self, '_selection_pressure', 1.5),
                "selection_method": settings["selection_method"],
                "crossover_method": settings["crossover_method"],
                "mutation_method": settings["mutation_method"],
                "tournament_size": settings["tournament_size"]
            },
            "constraints": {
                "max_apm_constraint": getattr(self, '_max_apm_constraint', 300),
                "enable_resource_constraints": getattr(self, '_enable_resource_constraints', True),
                "mineral_limit": getattr(self, '_mineral_limit', 2000),
                "gas_limit": getattr(self, '_gas_limit', 1000),
                "enforce_tech_tree_requirements": getattr(self, '_enforce_tech_tree_requirements', True)
            }
        }

    def set_data(self, data: Dict[str, Any]) -> None:
        """
        Set the optimization settings data (backward compatibility).

        Args:
            data (Dict[str, Any]): Dictionary containing settings data organized by category:
                - general: Max time and max APM
                - scouting: Scouting worker configuration
                - ga_basic: Basic genetic algorithm parameters
                - ga_advanced: Advanced genetic algorithm parameters
                - constraints: Build order constraints
        """
        # Store general settings
        general = data.get("general", {})
        self._max_time = general.get("max_time", 600)
        self._max_apm = general.get("max_apm", 200)

        # Store scouting settings
        scouting = data.get("scouting", {})
        self._enable_scouting_worker = scouting.get(
            "enable_scouting_worker", False)
        self._scouting_worker_time = scouting.get("scouting_worker_time", 60)
        self._scouting_worker_dies = scouting.get(
            "scouting_worker_dies", False)
        self._scouting_worker_returns = scouting.get(
            "scouting_worker_returns", False)

        # Store constraint settings
        constraints = data.get("constraints", {})
        self._max_apm_constraint = constraints.get("max_apm_constraint", 300)
        self._enable_resource_constraints = constraints.get(
            "enable_resource_constraints", True)
        self._mineral_limit = constraints.get("mineral_limit", 2000)
        self._gas_limit = constraints.get("gas_limit", 1000)
        self._enforce_tech_tree_requirements = constraints.get(
            "enforce_tech_tree_requirements", True)

        # Extract GA settings from the nested structure
        ga_basic = data.get("ga_basic", {})
        ga_advanced = data.get("ga_advanced", {})

        settings = {}

        # Map from old structure to new structure
        if "population_size" in ga_basic:
            settings["population_size"] = ga_basic["population_size"]
        if "generations" in ga_basic:
            settings["generations"] = ga_basic["generations"]
        if "mutation_rate" in ga_basic:
            settings["mutation_rate"] = ga_basic["mutation_rate"]
        if "crossover_rate" in ga_basic:
            settings["crossover_rate"] = ga_basic["crossover_rate"]
        if "elite_size" in ga_advanced:
            settings["elite_percentage"] = ga_advanced["elite_size"]
        if "selection_method" in ga_advanced:
            settings["selection_method"] = ga_advanced["selection_method"]
        if "crossover_method" in ga_advanced:
            settings["crossover_method"] = ga_advanced["crossover_method"]
        if "mutation_method" in ga_advanced:
            settings["mutation_method"] = ga_advanced["mutation_method"]
        if "tournament_size" in ga_advanced:
            settings["tournament_size"] = ga_advanced["tournament_size"]

        # Store selection pressure
        if "selection_pressure" in ga_advanced:
            self._selection_pressure = ga_advanced["selection_pressure"]

        self.set_settings(settings)
