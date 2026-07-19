"""
Refactored Child Window for SpearOfAdun application.
Uses modular widget classes instead of monolithic implementation.
"""

import os
from typing import Optional, Dict, Any, List
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QComboBox, QLabel, QMessageBox, QFileDialog
)
from PySide6.QtCore import QTimer, QThread, Signal
from ga_sc.ui.results_widget import ResultsWidget
from ga_sc.ui.settings_widget import SettingsWidget
from ga_sc.ui.target_widget import TargetWidget
from ga_sc.ui.visualization_widget import BuildOrderVisualizationWidget
from ga_sc.ui.waypoints_widget import WaypointsWidget

from ga_sc.sc2.version import SC2Version
from ga_sc.sc2.race_types import RaceType
from ga_sc.sc2.race_info import RACE_INFO_MAP
from ga_sc.GA import GAEngine
from ga_sc.sc2.engine import SC2Engine


class OptimizationThread(QThread):
    """Thread for running genetic algorithm optimization."""

    # population, generation, best_fitness, total_generations
    progress_updated = Signal(int, int, float, int)
    optimization_complete = Signal(dict)  # results

    def __init__(self, engine: SC2Engine, target_data: Dict[str, Any]):
        super().__init__()
        self.engine = engine
        self.target_data = target_data
        self._stop_requested = False

    def _convert_chromosome_to_build_order(self, chromosome_data: Dict[str, Any]) -> List[str]:
        """
        Convert chromosome genes to readable build order format.

        Args:
            chromosome_data: Dictionary containing chromosome data with genes

        Returns:
            List of formatted build order commands
        """
        if not chromosome_data or "genes" not in chromosome_data:
            return []

        build_order = []
        genes = chromosome_data["genes"]

        # Sort genes by time for chronological order
        sorted_genes = sorted(genes, key=lambda g: g.get("time", 0))

        for i, gene in enumerate(sorted_genes):
            command_type = gene.get("type", "")
            time = gene.get("time", 0)

            if command_type == "build_unit":
                unit = gene.get("unit", "Unknown Unit")
                build_order.append(f"{time:6.1f}s - Build {unit}")
            elif command_type == "build_building":
                building = gene.get("building", "Unknown Building")
                build_order.append(f"{time:6.1f}s - Build {building}")
            elif command_type == "research_upgrade":
                upgrade = gene.get("upgrade", "Unknown Upgrade")
                build_order.append(f"{time:6.1f}s - Research {upgrade}")
            else:
                build_order.append(f"{time:6.1f}s - {command_type}")

        return build_order

    def run(self):
        """
        Run the optimization in a separate thread.

        Creates a GA engine, sets up target data, and runs the optimization
        with progress and stop callbacks. Emits results or error information
        when complete.

        Raises:
            Exception: If optimization fails, emits error as results
        """
        try:
            # Create GA engine
            self.ga_engine = GAEngine(self.engine)

            # Configure GA engine from settings
            settings_data = self.target_data.get("settings", {})
            self.ga_engine.configure_from_settings(settings_data)

            # Set up the target data
            target_data = {k: v for k,
                           v in self.target_data.items() if k != "settings"}
            self.ga_engine.set_target(target_data)

            # Run optimization with progress callback
            results = self.ga_engine.optimize_with_progress(
                progress_callback=self._progress_callback
            )

            if not self._stop_requested:
                # Convert best_chromosome to readable build order
                if "best_chromosome" in results and results["best_chromosome"]:
                    results["best_build_order"] = self._convert_chromosome_to_build_order(
                        results["best_chromosome"])

                # Add population size to results
                results["population_size"] = self.ga_engine.configuration.population_size

                self.optimization_complete.emit(results)

        except Exception as e:
            # Emit error as results
            self.optimization_complete.emit({
                "error": str(e),
                "success": False
            })

    def _progress_callback(self, population: int, generation: int, best_fitness: float):
        """
        Callback for optimization progress updates.

        Args:
            population (int): Current population number
            generation (int): Current generation number
            best_fitness (float): Best fitness value found so far

        Emits progress_updated signal to update the UI with current progress.
        """
        # Get total generations from the GA engine configuration
        total_generations = self.ga_engine.configuration.generations if hasattr(
            self, 'ga_engine') else 1000
        self.progress_updated.emit(
            population, generation, best_fitness, total_generations)

    def stop(self):
        """
        Request the optimization to stop.

        Sets the stop flag which will be checked by the optimization
        loop to gracefully terminate the process.
        """
        self._stop_requested = True


class ChildWindow(QWidget):
    """Refactored child window using modular widgets."""

    def __init__(self, parent, version: SC2Version, race_name: Optional[str] = None):
        super().__init__(parent)
        self.version = version
        self.race_name = race_name or "Protoss"
        self.race_info = RACE_INFO_MAP.get(RaceType(self.race_name))

        # Widget instances
        self.target_widget: Optional[TargetWidget] = None
        self.waypoints_widget: Optional[WaypointsWidget] = None
        self.settings_widget: Optional[SettingsWidget] = None
        self.results_widget: Optional[ResultsWidget] = None

        # UI components
        self.tab_widget: Optional[QTabWidget] = None
        self.race_combo: Optional[QComboBox] = None

        # Optimization
        self.optimization_thread: Optional[OptimizationThread] = None
        self.timer: Optional[QTimer] = None
        self.sc2_engine: Optional[SC2Engine] = None

        # File handling
        self.current_file_path: Optional[str] = None

        self._setup_ui()
        self._load_race_data()

    def _setup_ui(self):
        """
        Setup the main UI components.

        Creates the toolbar with race selection, tab widget with all four widgets
        (Target, Waypoints, Settings, Results), and connects all signals.
        """
        layout = QVBoxLayout(self)

        # Toolbar
        toolbar_layout = QHBoxLayout()

        # Race selection
        race_label = QLabel("Race:")
        self.race_combo = QComboBox()
        self.race_combo.addItems(["Protoss", "Terran", "Zerg"])
        self.race_combo.setCurrentText(self.race_name)
        self.race_combo.currentTextChanged.connect(self._on_race_changed)

        toolbar_layout.addWidget(race_label)
        toolbar_layout.addWidget(self.race_combo)
        toolbar_layout.addStretch()

        layout.addLayout(toolbar_layout)

        # Tab widget
        self.tab_widget = QTabWidget()

        # Create and add widgets
        self.target_widget = TargetWidget()
        self.waypoints_widget = WaypointsWidget()
        self.settings_widget = SettingsWidget()
        self.results_widget = ResultsWidget()
        self.visualization_widget = BuildOrderVisualizationWidget()

        # Initialize widgets
        self.target_widget.initialize()
        self.waypoints_widget.initialize()
        self.settings_widget.initialize()
        self.results_widget.initialize()
        self.visualization_widget.initialize()

        # Set version and race for all widgets
        for widget in [self.target_widget, self.waypoints_widget,
                       self.settings_widget, self.results_widget, self.visualization_widget]:
            widget.set_version(self.version)
            widget.set_race(self.race_name)

        # Add tabs
        self.tab_widget.addTab(self.target_widget, "Target")
        self.tab_widget.addTab(self.waypoints_widget, "Waypoints")
        self.tab_widget.addTab(self.settings_widget, "Settings")
        self.tab_widget.addTab(self.results_widget, "Results")
        self.tab_widget.addTab(self.visualization_widget, "Visualization")

        layout.addWidget(self.tab_widget)

        # Connect widget signals
        self._connect_widget_signals()

        # Initialize SC2 engine
        self.sc2_engine = SC2Engine(self.version)

        # Setup timer for progress updates
        self.timer = QTimer()
        self.timer.timeout.connect(self._on_timer)

    def _connect_widget_signals(self):
        """
        Connect signals from all widgets to their respective handlers.

        Connects data_changed signals from all widgets and optimization
        control buttons from the results widget.
        """
        if self.target_widget:
            self.target_widget.data_changed.connect(self._on_data_changed)
        if self.waypoints_widget:
            self.waypoints_widget.data_changed.connect(self._on_data_changed)
        if self.settings_widget:
            self.settings_widget.data_changed.connect(self._on_data_changed)
        if self.results_widget:
            # Connect optimization buttons
            if self.results_widget.start_btn:
                self.results_widget.start_btn.clicked.connect(
                    self._start_optimization)
            if self.results_widget.stop_btn:
                self.results_widget.stop_btn.clicked.connect(
                    self._stop_optimization)
            if self.results_widget.save_btn:
                self.results_widget.save_btn.clicked.connect(
                    self._save_results)

    def _load_race_data(self):
        """
        Load race-specific data and update all widgets.

        Updates all widgets with the current race information,
        including unit/building lists and race-specific settings.
        """
        if self.race_info:
            # Update all widgets with new race data
            for widget in [self.target_widget, self.waypoints_widget,
                           self.settings_widget, self.results_widget, self.visualization_widget]:
                if widget:
                    widget.set_race(self.race_name)

    def _on_race_changed(self, new_race: str):
        """
        Handle race selection changes.

        Args:
            new_race (str): The newly selected race name

        Updates the race information and reloads race-specific data
        for all widgets.
        """
        self.race_name = new_race
        self.race_info = RACE_INFO_MAP.get(RaceType(self.race_name))
        self._load_race_data()

    def _on_data_changed(self):
        """
        Handle data changes in any widget.

        This method is called whenever any widget's data changes.
        Could be used to enable/disable optimization button or
        mark the document as modified.
        """
        # This could be used to enable/disable optimization button
        # or to mark the document as modified
        pass

    def _start_optimization(self):
        """
        Start the genetic algorithm optimization process.

        Collects data from all widgets, creates the SC2 engine,
        starts the optimization thread, and updates the UI to show
        that optimization is running.

        Raises:
            Exception: If optimization fails to start
        """
        try:
            # Collect data from all widgets
            target_data = self.target_widget.get_data()
            waypoints_data = self.waypoints_widget.get_data()
            settings_data = self.settings_widget.get_data()

            # Combine all data
            optimization_data = {
                **target_data,
                **waypoints_data,
                "settings": settings_data,
                "version": self.version.name,
                "race": self.race_name
            }

            # Update SC2 engine with current data
            self.sc2_engine.set_target(target_data)

            # Create and start optimization thread
            self.optimization_thread = OptimizationThread(
                self.sc2_engine, optimization_data)
            self.optimization_thread.progress_updated.connect(
                self._on_progress_updated)
            self.optimization_thread.optimization_complete.connect(
                self._on_optimization_complete)

            self.optimization_thread.start()

            # Update UI
            self.results_widget.set_optimization_running(True)
            self.results_widget.clear_results()

            # Start timer for progress updates
            self.timer.start(100)  # Update every 100ms

        except Exception as e:
            QMessageBox.critical(self, "Optimization Error",
                                 f"Failed to start optimization: {e}")

    def _stop_optimization(self):
        """
        Stop the genetic algorithm optimization process.

        Stops the optimization thread if it's running and updates
        the UI to show that optimization has stopped.
        """
        if self.optimization_thread and self.optimization_thread.isRunning():
            self.optimization_thread.stop()
            self.optimization_thread.wait()

        # Update UI
        self.results_widget.set_optimization_running(False)
        self.timer.stop()

    def _on_progress_updated(self, population: int, generation: int, best_fitness: float, total_generations: int):
        """
        Handle optimization progress updates from the GA engine.

        Args:
            population (int): Current population number
            generation (int): Current generation number
            best_fitness (float): Best fitness value found so far
            total_generations (int): Total number of generations to run

        Updates the results widget with the current progress information.
        """
        self.results_widget.set_progress(
            population, generation, best_fitness, total_generations)

    def _on_optimization_complete(self, results: Dict[str, Any]):
        """
        Handle optimization completion.

        Args:
            results (Dict[str, Any]): Optimization results or error information

        Stops the timer, updates the UI, and either displays results
        or shows an error message if optimization failed.
        """
        # Stop timer
        self.timer.stop()

        # Update UI
        self.results_widget.set_optimization_running(False)

        if results.get("success", True) and "error" not in results:
            self.results_widget.set_results(results)

            # Update visualization with the optimized build order
            if hasattr(self, 'sc2_engine') and self.sc2_engine:
                self.visualization_widget.set_build_order(self.sc2_engine)
        else:
            error_msg = results.get("error", "Unknown error occurred")
            QMessageBox.critical(self, "Optimization Error",
                                 f"Optimization failed: {error_msg}")

    def _save_results(self):
        """
        Save optimization results to a text file.

        Opens a file dialog for the user to choose where to save
        the results, then writes the results text to the selected file.

        Raises:
            Exception: If file writing fails
        """
        if not self.results_widget.results_text:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Results", "", "Text Files (*.txt);;All Files (*)"
        )

        if file_path:
            try:
                with open(file_path, 'w') as f:
                    f.write(self.results_widget.results_text.toPlainText())
                QMessageBox.information(
                    self, "Save Results", "Results saved successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Save Error",
                                     f"Failed to save results: {e}")

    def do_save(self):
        """
        Save the current build order configuration.

        If a file path is already set, saves to that location.
        Otherwise, calls do_save_as() to prompt for a new file location.
        """
        if self.current_file_path:
            self._save_to_file(self.current_file_path)
        else:
            self.do_save_as()

    def do_save_as(self):
        """
        Save the current build order with a new filename.

        Opens a file dialog for the user to choose where to save
        the build order configuration, then saves to the selected location.
        """
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Build Order", "",
            "SpearOfAdun Files (*.xml);;All Files (*)"
        )
        if file_path:
            self.current_file_path = file_path
            self._save_to_file(file_path)

    def _save_to_file(self, file_path: str):
        """
        Save build order configuration to a file.

        Args:
            file_path (str): Path where to save the build order file

        Collects all data from widgets and saves it as XML format.
        The XML structure includes version, race, target configuration,
        waypoints, settings, and results data.

        Raises:
            Exception: If file writing fails
        """
        try:
            # Get all data from widgets
            data = self.get_data()

            # Create XML structure
            import xml.etree.ElementTree as ET
            from xml.dom import minidom

            # Create root element
            root = ET.Element("SpearOfAdunBuildOrder")
            root.set("version", "1.0")
            root.set("sc2_version", data.get("version", ""))
            root.set("race", data.get("race", ""))

            # Add target configuration
            target_data = data.get("target", {})
            target_elem = ET.SubElement(root, "Target")

            # Target time and supply
            if "target_time" in target_data:
                ET.SubElement(target_elem, "Time").text = str(
                    target_data["target_time"])
            if "target_supply" in target_data:
                ET.SubElement(target_elem, "Supply").text = str(
                    target_data["target_supply"])

            # Target units
            units_elem = ET.SubElement(target_elem, "Units")
            for unit in target_data.get("units", []):
                unit_elem = ET.SubElement(units_elem, "Unit")
                ET.SubElement(unit_elem, "Name").text = unit.get("name", "")
                ET.SubElement(unit_elem, "Count").text = str(
                    unit.get("count", 0))

            # Target buildings
            buildings_elem = ET.SubElement(target_elem, "Buildings")
            for building in target_data.get("buildings", []):
                building_elem = ET.SubElement(buildings_elem, "Building")
                ET.SubElement(building_elem, "Name").text = building.get(
                    "name", "")
                ET.SubElement(building_elem, "Count").text = str(
                    building.get("count", 0))

            # Target upgrades
            upgrades_elem = ET.SubElement(target_elem, "Upgrades")
            for upgrade in target_data.get("upgrades", []):
                upgrade_elem = ET.SubElement(upgrades_elem, "Upgrade")
                ET.SubElement(upgrade_elem, "Name").text = upgrade.get(
                    "name", "")

            # Add waypoints
            waypoints_data = data.get("waypoints", {})
            waypoints_elem = ET.SubElement(root, "Waypoints")
            for waypoint in waypoints_data.get("waypoints", []):
                wp_elem = ET.SubElement(waypoints_elem, "Waypoint")
                ET.SubElement(wp_elem, "Time").text = str(
                    waypoint.get("time", 0.0))
                ET.SubElement(wp_elem, "Supply").text = str(
                    waypoint.get("supply", 0))

                # Waypoint units
                wp_units_elem = ET.SubElement(wp_elem, "Units")
                for unit in waypoint.get("units", []):
                    unit_elem = ET.SubElement(wp_units_elem, "Unit")
                    ET.SubElement(unit_elem, "Name").text = unit.get(
                        "name", "")
                    ET.SubElement(unit_elem, "Count").text = str(
                        unit.get("count", 0))

                # Waypoint buildings
                wp_buildings_elem = ET.SubElement(wp_elem, "Buildings")
                for building in waypoint.get("buildings", []):
                    building_elem = ET.SubElement(
                        wp_buildings_elem, "Building")
                    ET.SubElement(building_elem, "Name").text = building.get(
                        "name", "")
                    ET.SubElement(building_elem, "Count").text = str(
                        building.get("count", 0))

                # Waypoint upgrades
                wp_upgrades_elem = ET.SubElement(wp_elem, "Upgrades")
                for upgrade in waypoint.get("upgrades", []):
                    upgrade_elem = ET.SubElement(wp_upgrades_elem, "Upgrade")
                    ET.SubElement(upgrade_elem, "Name").text = upgrade.get(
                        "name", "")

            # Add settings
            settings_data = data.get("settings", {})
            settings_elem = ET.SubElement(root, "Settings")

            # General settings
            general_data = settings_data.get("general", {})
            general_elem = ET.SubElement(settings_elem, "GeneralSettings")
            ET.SubElement(general_elem, "MaxTime").text = str(
                general_data.get("max_time", 600))
            ET.SubElement(general_elem, "MaxAPM").text = str(
                general_data.get("max_apm", 200))

            # Scouting settings
            scouting_data = settings_data.get("scouting", {})
            scouting_elem = ET.SubElement(settings_elem, "ScoutingSettings")
            ET.SubElement(scouting_elem, "EnableScoutingWorker").text = str(
                scouting_data.get("enable_scouting_worker", False))
            ET.SubElement(scouting_elem, "ScoutingWorkerTime").text = str(
                scouting_data.get("scouting_worker_time", 60))
            ET.SubElement(scouting_elem, "ScoutingWorkerDies").text = str(
                scouting_data.get("scouting_worker_dies", False))
            ET.SubElement(scouting_elem, "ScoutingWorkerReturns").text = str(
                scouting_data.get("scouting_worker_returns", False))

            # Basic GA settings
            ga_basic_data = settings_data.get("ga_basic", {})
            ga_basic_elem = ET.SubElement(
                settings_elem, "GeneticAlgorithmBasic")
            ET.SubElement(ga_basic_elem, "PopulationSize").text = str(
                ga_basic_data.get("population_size", 100))
            ET.SubElement(ga_basic_elem, "Generations").text = str(
                ga_basic_data.get("generations", 1000))
            ET.SubElement(ga_basic_elem, "MutationRate").text = str(
                ga_basic_data.get("mutation_rate", 0.1))
            ET.SubElement(ga_basic_elem, "CrossoverRate").text = str(
                ga_basic_data.get("crossover_rate", 0.8))

            # Advanced GA settings
            ga_advanced_data = settings_data.get("ga_advanced", {})
            ga_advanced_elem = ET.SubElement(
                settings_elem, "GeneticAlgorithmAdvanced")
            ET.SubElement(ga_advanced_elem, "EliteSize").text = str(
                ga_advanced_data.get("elite_size", 0.1))
            ET.SubElement(ga_advanced_elem, "SelectionPressure").text = str(
                ga_advanced_data.get("selection_pressure", 1.5))
            ET.SubElement(ga_advanced_elem, "SelectionMethod").text = str(
                ga_advanced_data.get("selection_method", "tournament"))
            ET.SubElement(ga_advanced_elem, "CrossoverMethod").text = str(
                ga_advanced_data.get("crossover_method", "single_point"))
            ET.SubElement(ga_advanced_elem, "MutationMethod").text = str(
                ga_advanced_data.get("mutation_method", "random"))
            ET.SubElement(ga_advanced_elem, "TournamentSize").text = str(
                ga_advanced_data.get("tournament_size", 3))

            # Build order constraints
            constraints_data = settings_data.get("constraints", {})
            constraints_elem = ET.SubElement(
                settings_elem, "BuildOrderConstraints")
            ET.SubElement(constraints_elem, "MaxAPMConstraint").text = str(
                constraints_data.get("max_apm_constraint", 300))
            ET.SubElement(constraints_elem, "EnableResourceConstraints").text = str(
                constraints_data.get("enable_resource_constraints", True))
            ET.SubElement(constraints_elem, "MineralLimit").text = str(
                constraints_data.get("mineral_limit", 2000))
            ET.SubElement(constraints_elem, "GasLimit").text = str(
                constraints_data.get("gas_limit", 1000))
            ET.SubElement(constraints_elem, "EnforceTechTreeRequirements").text = str(
                constraints_data.get("enforce_tech_tree_requirements", True))

            # Add results (if any)
            results_data = data.get("results", {})
            if results_data:
                results_elem = ET.SubElement(root, "Results")
                ET.SubElement(results_elem, "BestFitness").text = str(
                    results_data.get("best_fitness", 0.0))
                ET.SubElement(results_elem, "Generations").text = str(
                    results_data.get("generations", 0))
                ET.SubElement(results_elem, "ExecutionTime").text = str(
                    results_data.get("execution_time", 0.0))

                # Best build order
                best_build_order = results_data.get("best_build_order", [])
                if best_build_order:
                    build_order_elem = ET.SubElement(
                        results_elem, "BestBuildOrder")
                    for command in best_build_order:
                        cmd_elem = ET.SubElement(build_order_elem, "Command")
                        ET.SubElement(cmd_elem, "Type").text = command.get(
                            "type", "")
                        ET.SubElement(cmd_elem, "Target").text = command.get(
                            "target", "")
                        ET.SubElement(cmd_elem, "Time").text = str(
                            command.get("time", 0.0))

            # Create pretty XML string
            xml_str = minidom.parseString(
                ET.tostring(root)).toprettyxml(indent="  ")

            # Write to file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(xml_str)

            QMessageBox.information(
                self, "Save Success", f"Build order saved to {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Save Error",
                                 f"Failed to save file: {e}")

    def _load_from_file(self, file_path: str):
        """
        Load build order configuration from a file.

        Args:
            file_path (str): Path to the build order file to load

        Loads XML format build order data and distributes it to widgets.
        Supports the same XML structure as _save_to_file.

        Raises:
            Exception: If file reading or parsing fails
        """
        try:
            import xml.etree.ElementTree as ET

            # Parse XML file
            tree = ET.parse(file_path)
            root = tree.getroot()

            # Initialize data dictionary
            data = {}

            # Extract version and race
            data["version"] = root.get("sc2_version", "")
            data["race"] = root.get("race", "")

            # Extract target configuration
            target_data = {}
            target_elem = root.find("Target")
            if target_elem is not None:
                # Time and supply
                time_elem = target_elem.find("Time")
                if time_elem is not None:
                    target_data["target_time"] = float(time_elem.text)

                supply_elem = target_elem.find("Supply")
                if supply_elem is not None:
                    target_data["target_supply"] = int(supply_elem.text)

                # Units
                units = []
                units_elem = target_elem.find("Units")
                if units_elem is not None:
                    for unit_elem in units_elem.findall("Unit"):
                        unit = {
                            "name": unit_elem.find("Name").text if unit_elem.find("Name") is not None else "",
                            "count": int(unit_elem.find("Count").text) if unit_elem.find("Count") is not None else 0
                        }
                        units.append(unit)
                target_data["units"] = units

                # Buildings
                buildings = []
                buildings_elem = target_elem.find("Buildings")
                if buildings_elem is not None:
                    for building_elem in buildings_elem.findall("Building"):
                        building = {
                            "name": building_elem.find("Name").text if building_elem.find("Name") is not None else "",
                            "count": int(building_elem.find("Count").text) if building_elem.find("Count") is not None else 0
                        }
                        buildings.append(building)
                target_data["buildings"] = buildings

                # Upgrades
                upgrades = []
                upgrades_elem = target_elem.find("Upgrades")
                if upgrades_elem is not None:
                    for upgrade_elem in upgrades_elem.findall("Upgrade"):
                        upgrade = {
                            "name": upgrade_elem.find("Name").text if upgrade_elem.find("Name") is not None else ""
                        }
                        upgrades.append(upgrade)
                target_data["upgrades"] = upgrades

            data["target"] = target_data

            # Extract waypoints
            waypoints_data = {"waypoints": []}
            waypoints_elem = root.find("Waypoints")
            if waypoints_elem is not None:
                for wp_elem in waypoints_elem.findall("Waypoint"):
                    waypoint = {
                        "time": float(wp_elem.find("Time").text) if wp_elem.find("Time") is not None else 0.0,
                        "supply": int(wp_elem.find("Supply").text) if wp_elem.find("Supply") is not None else 0
                    }

                    # Waypoint units
                    waypoint["units"] = []
                    wp_units_elem = wp_elem.find("Units")
                    if wp_units_elem is not None:
                        for unit_elem in wp_units_elem.findall("Unit"):
                            unit = {
                                "name": unit_elem.find("Name").text if unit_elem.find("Name") is not None else "",
                                "count": int(unit_elem.find("Count").text) if unit_elem.find("Count") is not None else 0
                            }
                            waypoint["units"].append(unit)

                    # Waypoint buildings
                    waypoint["buildings"] = []
                    wp_buildings_elem = wp_elem.find("Buildings")
                    if wp_buildings_elem is not None:
                        for building_elem in wp_buildings_elem.findall("Building"):
                            building = {
                                "name": building_elem.find("Name").text if building_elem.find("Name") is not None else "",
                                "count": int(building_elem.find("Count").text) if building_elem.find("Count") is not None else 0
                            }
                            waypoint["buildings"].append(building)

                    # Waypoint upgrades
                    waypoint["upgrades"] = []
                    wp_upgrades_elem = wp_elem.find("Upgrades")
                    if wp_upgrades_elem is not None:
                        for upgrade_elem in wp_upgrades_elem.findall("Upgrade"):
                            upgrade = {
                                "name": upgrade_elem.find("Name").text if upgrade_elem.find("Name") is not None else ""
                            }
                            waypoint["upgrades"].append(upgrade)

                    waypoints_data["waypoints"].append(waypoint)

            data["waypoints"] = waypoints_data

            # Extract settings
            settings_data = {}
            settings_elem = root.find("Settings")
            if settings_elem is not None:
                # Load general settings
                general_elem = settings_elem.find("GeneralSettings")
                if general_elem is not None:
                    settings_data["general"] = {
                        "max_time": int(general_elem.find("MaxTime").text) if general_elem.find("MaxTime") is not None else 600,
                        "max_apm": int(general_elem.find("MaxAPM").text) if general_elem.find("MaxAPM") is not None else 200
                    }
                else:
                    settings_data["general"] = {
                        "max_time": 600, "max_apm": 200}

                # Load scouting settings
                scouting_elem = settings_elem.find("ScoutingSettings")
                if scouting_elem is not None:
                    settings_data["scouting"] = {
                        "enable_scouting_worker": scouting_elem.find("EnableScoutingWorker").text.lower() == "true" if scouting_elem.find("EnableScoutingWorker") is not None else False,
                        "scouting_worker_time": float(scouting_elem.find("ScoutingWorkerTime").text) if scouting_elem.find("ScoutingWorkerTime") is not None else 60,
                        "scouting_worker_dies": scouting_elem.find("ScoutingWorkerDies").text.lower() == "true" if scouting_elem.find("ScoutingWorkerDies") is not None else False,
                        "scouting_worker_returns": scouting_elem.find("ScoutingWorkerReturns").text.lower() == "true" if scouting_elem.find("ScoutingWorkerReturns") is not None else False
                    }
                else:
                    settings_data["scouting"] = {"enable_scouting_worker": False, "scouting_worker_time": 60,
                                                 "scouting_worker_dies": False, "scouting_worker_returns": False}

                # Load basic GA settings
                ga_basic_elem = settings_elem.find("GeneticAlgorithmBasic")
                if ga_basic_elem is not None:
                    settings_data["ga_basic"] = {
                        "population_size": int(ga_basic_elem.find("PopulationSize").text) if ga_basic_elem.find("PopulationSize") is not None else 100,
                        "generations": int(ga_basic_elem.find("Generations").text) if ga_basic_elem.find("Generations") is not None else 1000,
                        "mutation_rate": float(ga_basic_elem.find("MutationRate").text) if ga_basic_elem.find("MutationRate") is not None else 0.1,
                        "crossover_rate": float(ga_basic_elem.find("CrossoverRate").text) if ga_basic_elem.find("CrossoverRate") is not None else 0.8
                    }
                else:
                    settings_data["ga_basic"] = {
                        "population_size": 100, "generations": 1000, "mutation_rate": 0.1, "crossover_rate": 0.8}

                # Load advanced GA settings
                ga_advanced_elem = settings_elem.find(
                    "GeneticAlgorithmAdvanced")
                if ga_advanced_elem is not None:
                    settings_data["ga_advanced"] = {
                        "elite_size": float(ga_advanced_elem.find("EliteSize").text) if ga_advanced_elem.find("EliteSize") is not None else 0.1,
                        "selection_pressure": float(ga_advanced_elem.find("SelectionPressure").text) if ga_advanced_elem.find("SelectionPressure") is not None else 1.5,
                        "selection_method": ga_advanced_elem.find("SelectionMethod").text if ga_advanced_elem.find("SelectionMethod") is not None else "tournament",
                        "crossover_method": ga_advanced_elem.find("CrossoverMethod").text if ga_advanced_elem.find("CrossoverMethod") is not None else "single_point",
                        "mutation_method": ga_advanced_elem.find("MutationMethod").text if ga_advanced_elem.find("MutationMethod") is not None else "random",
                        "tournament_size": int(ga_advanced_elem.find("TournamentSize").text) if ga_advanced_elem.find("TournamentSize") is not None else 3
                    }
                else:
                    settings_data["ga_advanced"] = {"elite_size": 0.1, "selection_pressure": 1.5, "selection_method": "tournament",
                                                    "crossover_method": "single_point", "mutation_method": "random", "tournament_size": 3}

                # Load build order constraints
                constraints_elem = settings_elem.find("BuildOrderConstraints")
                if constraints_elem is not None:
                    settings_data["constraints"] = {
                        "max_apm_constraint": int(constraints_elem.find("MaxAPMConstraint").text) if constraints_elem.find("MaxAPMConstraint") is not None else 300,
                        "enable_resource_constraints": constraints_elem.find("EnableResourceConstraints").text.lower() == "true" if constraints_elem.find("EnableResourceConstraints") is not None else True,
                        "mineral_limit": int(constraints_elem.find("MineralLimit").text) if constraints_elem.find("MineralLimit") is not None else 2000,
                        "gas_limit": int(constraints_elem.find("GasLimit").text) if constraints_elem.find("GasLimit") is not None else 1000,
                        "enforce_tech_tree_requirements": constraints_elem.find("EnforceTechTreeRequirements").text.lower() == "true" if constraints_elem.find("EnforceTechTreeRequirements") is not None else True
                    }
                else:
                    settings_data["constraints"] = {"max_apm_constraint": 300, "enable_resource_constraints": True,
                                                    "mineral_limit": 2000, "gas_limit": 1000, "enforce_tech_tree_requirements": True}

                # Handle legacy format for backward compatibility
                if not settings_data.get("general"):
                    game_settings_elem = settings_elem.find("GameSettings")
                    if game_settings_elem is not None:
                        settings_data["general"] = {
                            "max_time": int(game_settings_elem.find("MaxTime").text) if game_settings_elem.find("MaxTime") is not None else 600,
                            "max_apm": int(game_settings_elem.find("MaxAPM").text) if game_settings_elem.find("MaxAPM") is not None else 200
                        }
                        settings_data["scouting"] = {
                            "enable_scouting_worker": game_settings_elem.find("ScoutingWorker").text.lower() == "true" if game_settings_elem.find("ScoutingWorker") is not None else False,
                            "scouting_worker_time": 60,
                            "scouting_worker_dies": False,
                            "scouting_worker_returns": False
                        }

                if not settings_data.get("ga_basic"):
                    ga_settings_elem = settings_elem.find("GeneticAlgorithm")
                    if ga_settings_elem is not None:
                        settings_data["ga_basic"] = {
                            "population_size": int(ga_settings_elem.find("PopulationSize").text) if ga_settings_elem.find("PopulationSize") is not None else 100,
                            "generations": int(ga_settings_elem.find("Generations").text) if ga_settings_elem.find("Generations") is not None else 1000,
                            "mutation_rate": float(ga_settings_elem.find("MutationRate").text) if ga_settings_elem.find("MutationRate") is not None else 0.1,
                            "crossover_rate": float(ga_settings_elem.find("CrossoverRate").text) if ga_settings_elem.find("CrossoverRate") is not None else 0.8
                        }
                        settings_data["ga_advanced"] = {"elite_size": 0.1, "selection_pressure": 1.5, "selection_method": "tournament",
                                                        "crossover_method": "single_point", "mutation_method": "random", "tournament_size": 3}
                        settings_data["constraints"] = {"max_apm_constraint": 300, "enable_resource_constraints": True,
                                                        "mineral_limit": 2000, "gas_limit": 1000, "enforce_tech_tree_requirements": True}

            data["settings"] = settings_data

            # Extract results (if any)
            results_data = {}
            results_elem = root.find("Results")
            if results_elem is not None:
                results_data["best_fitness"] = float(results_elem.find(
                    "BestFitness").text) if results_elem.find("BestFitness") is not None else 0.0
                results_data["generations"] = int(results_elem.find(
                    "Generations").text) if results_elem.find("Generations") is not None else 0
                results_data["execution_time"] = float(results_elem.find(
                    "ExecutionTime").text) if results_elem.find("ExecutionTime") is not None else 0.0

                # Best build order
                best_build_order = []
                build_order_elem = results_elem.find("BestBuildOrder")
                if build_order_elem is not None:
                    for cmd_elem in build_order_elem.findall("Command"):
                        command = {
                            "type": cmd_elem.find("Type").text if cmd_elem.find("Type") is not None else "",
                            "target": cmd_elem.find("Target").text if cmd_elem.find("Target") is not None else "",
                            "time": float(cmd_elem.find("Time").text) if cmd_elem.find("Time") is not None else 0.0
                        }
                        best_build_order.append(command)
                results_data["best_build_order"] = best_build_order

            data["results"] = results_data

            # Set the data in widgets
            self.set_data(data)

            # Update version and race if needed
            if data.get("version"):
                # Create SC2Version object with proper version string mapping
                version_name = data["version"]
                version_string = self._get_version_string(version_name)
                version = SC2Version(version_name, version_string)
                self.update_version(version)

            if data.get("race"):
                # Update the race combo box to reflect the loaded race
                if hasattr(self, 'race_combo'):
                    self.race_combo.setCurrentText(data["race"])
                self._on_race_changed(data["race"])

            QMessageBox.information(
                self, "Load Success", f"Build order loaded from {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Load Error",
                                 f"Failed to load file: {e}")

    def _on_timer(self):
        """
        Timer callback for progress updates.

        Called periodically during optimization to update UI elements.
        Currently a placeholder for additional progress update functionality.
        """
        # This could be used for additional progress updates
        pass

    def _get_version_string(self, version_name: str) -> str:
        """
        Get the version string for a given version name.

        Args:
            version_name (str): The version name (e.g., "Legacy of the Void")

        Returns:
            str: The version string (e.g., "3.0")
        """
        version_mapping = {
            "Wings of Liberty": "1.0",
            "Heart of the Swarm": "2.0",
            "Legacy of the Void": "3.0"
        }
        # Default to 1.0 if unknown
        return version_mapping.get(version_name, "1.0")

    def update_version(self, new_version: SC2Version):
        """
        Update the StarCraft 2 version for all widgets.

        Args:
            new_version (SC2Version): The new SC2 version to use

        Updates all widgets with the new version information,
        which affects available units, buildings, and game mechanics.
        """
        self.version = new_version
        for widget in [self.target_widget, self.waypoints_widget,
                       self.settings_widget, self.results_widget]:
            if widget:
                widget.set_version(new_version)

    def get_data(self) -> Dict[str, Any]:
        """
        Get all data from all widgets.

        Returns:
            Dict[str, Any]: Dictionary containing all configuration data
                - version: SC2 version name
                - race: Selected race name
                - target: Target widget data (units, buildings, time, supply)
                - waypoints: Waypoints widget data (waypoint list)
                - settings: Settings widget data (GA parameters, game settings)
                - results: Results widget data (current results and progress)
        """
        return {
            "version": self.version.name,
            "race": self.race_name,
            "target": self.target_widget.get_data() if self.target_widget else {},
            "waypoints": self.waypoints_widget.get_data() if self.waypoints_widget else {},
            "settings": self.settings_widget.get_data() if self.settings_widget else {},
            "results": self.results_widget.get_data() if self.results_widget else {}
        }

    def set_data(self, data: Dict[str, Any]):
        """
        Set data for all widgets.

        Args:
            data (Dict[str, Any]): Dictionary containing configuration data
                - target: Target widget data (units, buildings, time, supply)
                - waypoints: Waypoints widget data (waypoint list)
                - settings: Settings widget data (GA parameters, game settings)
                - results: Results widget data (current results and progress)

        Distributes the data to the appropriate widgets for display.
        """
        if self.target_widget:
            self.target_widget.set_data(data.get("target", {}))
        if self.waypoints_widget:
            self.waypoints_widget.set_data(data.get("waypoints", {}))
        if self.settings_widget:
            self.settings_widget.set_data(data.get("settings", {}))
        if self.results_widget:
            self.results_widget.set_data(data.get("results", {}))

    def closeEvent(self, event):
        """
        Handle window close event.

        Args:
            event: The close event object

        Stops any running optimization and cleans up resources
        before closing the window.
        """
        # Stop any running optimization
        if self.optimization_thread and self.optimization_thread.isRunning():
            self.optimization_thread.stop()
            self.optimization_thread.wait()

        # Stop timer
        if self.timer:
            self.timer.stop()

        event.accept()
