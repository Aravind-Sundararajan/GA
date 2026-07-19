"""
Waypoints widget for SpearOfAdun application.
Handles waypoint configuration and management.
"""

import traceback
from typing import List, Dict, Any, Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QTableWidget, QTableWidgetItem,
    QPushButton, QAbstractItemView
)
from PySide6.QtCore import Qt

from ga_sc.ui.base_widget import BaseWidget
from ga_sc.ui.delegates import UnitBuildingDelegate, MultiUnitBuildingDelegate
from ga_sc.sc2.waypoint import SC2Waypoint


class WaypointsWidget(BaseWidget):
    """Widget for managing waypoints in build orders."""

    waypoint_changed = BaseWidget.data_changed  # Alias for clarity

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        print(
            f"WaypointsWidget initialized: {self._version}, {self._race_name}")
        # Initialize waypoints list
        self.waypoints = []
        # Store delegates to prevent garbage collection
        self.units_delegate = None
        self.buildings_delegate = None
        self.upgrades_delegate = None
        # Remove the direct _setup_ui() call - let initialize() handle it

    def __repr__(self) -> str:
        return f"WaypointsWidget(version={self._version}, race={self._race_name})"

    def _setup_ui(self) -> None:
        """
        Setup the waypoints management UI.

        Creates the waypoints table with columns for time, supply, units, buildings, and upgrades,
        along with add/remove buttons. Sets up delegates for unit/building/upgrade selection.
        """
        print(f"Setting up waypoints UI: {self._version}, {self._race_name}")
        try:
            print("  Creating waypoints group...")
            # Waypoints group
            waypoints_group = QGroupBox("Waypoints")
            waypoints_layout = QVBoxLayout(waypoints_group)

            print("  Creating waypoints table...")
            # Waypoints table
            self.waypoints_table = QTableWidget()
            self.waypoints_table.setColumnCount(5)
            self.waypoints_table.setHorizontalHeaderLabels(
                ["Time", "Supply", "Units", "Buildings", "Upgrades"])
            self.waypoints_table.setRowCount(0)

            print("  Setting up delegates...")
            # Set up delegates for the waypoints table
            self._update_waypoints_table_delegates()
            print("  Delegates setup completed")

            print("  Setting up table edit triggers...")
            # Make the table editable
            self.waypoints_table.setEditTriggers(
                QAbstractItemView.EditTrigger.DoubleClicked | QAbstractItemView.EditTrigger.EditKeyPressed)

            print("  Connecting signals...")
            # Connect cell changed signal
            self.waypoints_table.itemChanged.connect(self._on_waypoint_changed)

            print("  Creating buttons...")
            # Add/Remove waypoint buttons
            waypoints_btn_layout = QHBoxLayout()
            self.add_waypoint_btn = QPushButton("Add Waypoint")
            self.add_waypoint_btn.clicked.connect(self._add_waypoint)
            self.remove_waypoint_btn = QPushButton("Remove Waypoint")
            self.remove_waypoint_btn.clicked.connect(self._remove_waypoint)

            waypoints_btn_layout.addWidget(self.add_waypoint_btn)
            waypoints_btn_layout.addWidget(self.remove_waypoint_btn)
            waypoints_btn_layout.addStretch()

            print("  Adding widgets to layout...")
            waypoints_layout.addWidget(self.waypoints_table)
            waypoints_layout.addLayout(waypoints_btn_layout)

            self.main_layout.addWidget(waypoints_group)
            self.main_layout.addStretch()
            print("  UI setup completed successfully")
        except Exception as e:
            print(f"Warning: Failed to setup waypoints UI: {e}")
            traceback.print_exc()
            # Create a minimal fallback UI
            self.waypoints_table = QTableWidget()
            self.add_waypoint_btn = QPushButton("Add Waypoint")
            self.remove_waypoint_btn = QPushButton("Remove Waypoint")

    def _update_waypoints_table_delegates(self):
        """
        Update the waypoints table delegates based on current version and race.

        Sets up combo box delegates for unit, building, and upgrade selection in waypoints
        based on the current SC2 version and selected race.
        """
        print(
            f"Updating waypoints table delegates: {self._version}, {self._race_name}")
        if not hasattr(self, 'waypoints_table') or self.waypoints_table is None:
            print("Warning: Waypoints table not available for delegate setup")
            return

        try:
            # Check if version and race are set
            if self._version is None or self._race_name is None:
                print("Warning: Version or race not set, skipping delegate setup")
                return

            print(
                f"Setting up delegates for version: {self._version.name}, race: {self._race_name}")

            # Test data loading first
            try:
                from ga_sc.data import get_unit_list, get_building_list, get_research_list
                units = get_unit_list(self._race_name)
                buildings = get_building_list(self._race_name)
                upgrades = get_research_list(self._race_name)
                print(
                    f"✅ Data loaded: {len(units)} units, {len(buildings)} buildings, {len(upgrades)} upgrades")
            except Exception as e:
                print(f"Warning: Failed to load data for delegates: {e}")
                return

            # Units column (column 2) - Use MultiUnitBuildingDelegate for multiple units with counts
            try:
                self.units_delegate = MultiUnitBuildingDelegate(
                    self._version.name, self._race_name, True)
                self.waypoints_table.setItemDelegateForColumn(
                    2, self.units_delegate)
                print("✅ Multi-unit delegate set for units column")
            except Exception as e:
                print(f"Warning: Failed to set units delegate: {e}")

            # Buildings column (column 3) - Use MultiUnitBuildingDelegate for multiple buildings with counts
            try:
                self.buildings_delegate = MultiUnitBuildingDelegate(
                    self._version.name, self._race_name, False)
                self.waypoints_table.setItemDelegateForColumn(
                    3, self.buildings_delegate)
                print("✅ Multi-unit delegate set for buildings column")
            except Exception as e:
                print(f"Warning: Failed to set buildings delegate: {e}")

            # Upgrades column (column 4)
            try:
                self.upgrades_delegate = UpgradeDelegate(
                    self._version.name, self._race_name)
                self.waypoints_table.setItemDelegateForColumn(
                    4, self.upgrades_delegate)
                print("✅ Upgrades delegate set")
            except Exception as e:
                print(f"Warning: Failed to set upgrades delegate: {e}")

        except Exception as e:
            print(f"Warning: Failed to update waypoints table delegates: {e}")
            traceback.print_exc()

    def _on_version_changed(self):
        """
        Handle SC2 version changes.

        Updates the table delegates when the SC2 version changes
        to reflect the new version's available units, buildings, and upgrades.
        """
        if self._is_initialized:
            self._update_waypoints_table_delegates()

    def _on_race_changed(self):
        """
        Handle race selection changes.

        Updates the table delegates when the race changes
        to reflect the new race's available units, buildings, and upgrades.
        """
        if self._is_initialized:
            self._update_waypoints_table_delegates()

    def _add_waypoint(self):
        """
        Add a new waypoint to the waypoints table.

        Creates a new SC2Waypoint with default values and adds it to the table.
        Emits the waypoint_changed signal.
        """
        if not self._is_initialized or not self.waypoints_table:
            return

        try:
            # Create a new waypoint with default values
            new_waypoint = SC2Waypoint(
                time=60.0,
                supply=20,
                units={},
                buildings={},
                upgrades=[]
            )

            # Add to the waypoints list
            self.waypoints.append(new_waypoint)

            # Refresh the table to show the new waypoint
            self._refresh_waypoints_table()

            # Emit the change signal
            self.waypoint_changed.emit()

        except Exception as e:
            print(f"Warning: Failed to add waypoint: {e}")
            traceback.print_exc()

    def _remove_waypoint(self):
        """
        Remove the selected waypoint from the waypoints table.

        Removes the currently selected waypoint from the waypoints list
        and refreshes the table. Emits the waypoint_changed signal.
        """
        if not self._is_initialized or not self.waypoints_table:
            return

        try:
            current_row = self.waypoints_table.currentRow()
            if current_row >= 0 and current_row < len(self.waypoints):
                # Remove from the waypoints list
                del self.waypoints[current_row]

                # Refresh the table
                self._refresh_waypoints_table()

                # Emit the change signal
                self.waypoint_changed.emit()

        except Exception as e:
            print(f"Warning: Failed to remove waypoint: {e}")
            traceback.print_exc()

    def _on_waypoint_changed(self, item: 'QTableWidgetItem') -> None:
        """
        Handle changes to waypoint table cells.

        Updates the corresponding SC2Waypoint object when a cell is edited.
        Parses the cell content and updates the appropriate waypoint field.

        Args:
            item: The table item that was changed
        """
        if not self._is_initialized or not self.waypoints_table:
            return

        try:
            row = item.row()
            column = item.column()
            value = item.text()

            if row >= len(self.waypoints):
                print(f"Warning: Row {row} out of bounds for waypoints list")
                return

            waypoint = self.waypoints[row]

            if column == 0:  # Time column
                try:
                    time_value = float(value)
                    waypoint.time = time_value
                    print(f"Updated waypoint {row} time to {time_value}")
                except ValueError:
                    print(f"Warning: Invalid time value: {value}")
                    # Revert to previous value
                    item.setText(str(waypoint.time))

            elif column == 1:  # Supply column
                try:
                    supply_value = int(value)
                    waypoint.supply = supply_value
                    print(f"Updated waypoint {row} supply to {supply_value}")
                except ValueError:
                    print(f"Warning: Invalid supply value: {value}")
                    # Revert to previous value
                    item.setText(str(waypoint.supply))

            elif column == 2:  # Units column
                # Parse units string (e.g., "Zealot:2, Stalker:1")
                units_dict = self._parse_units_buildings_string(value)
                waypoint.units = units_dict
                print(f"Updated waypoint {row} units to {units_dict}")

            elif column == 3:  # Buildings column
                # Parse buildings string (e.g., "Gateway:2, CyberneticsCore:1")
                buildings_dict = self._parse_units_buildings_string(value)
                waypoint.buildings = buildings_dict
                print(f"Updated waypoint {row} buildings to {buildings_dict}")

            elif column == 4:  # Upgrades column
                # Parse upgrades string (e.g., "DarkTemplarBlink, Charge")
                upgrades_list = self._parse_upgrades_string(value)
                waypoint.upgrades = upgrades_list
                print(f"Updated waypoint {row} upgrades to {upgrades_list}")

            # Emit the change signal
            self.waypoint_changed.emit()

        except Exception as e:
            print(f"Warning: Failed to handle waypoint change: {e}")
            traceback.print_exc()

    def _parse_units_buildings_string(self, text: str) -> Dict[str, int]:
        """
        Parse a string representation of units or buildings.

        Args:
            text: String in format "Name:Count, Name2:Count2" or "Name, Name2"

        Returns:
            Dictionary mapping names to counts
        """
        if not text.strip():
            return {}

        result = {}
        items = [item.strip() for item in text.split(',')]

        for item in items:
            if ':' in item:
                # Format: "Name:Count"
                parts = item.split(':', 1)
                if len(parts) == 2:
                    name = parts[0].strip()
                    try:
                        count = int(parts[1].strip())
                        if name and count > 0:
                            result[name] = count
                    except ValueError:
                        pass
            else:
                # Format: "Name" (count defaults to 1)
                name = item.strip()
                if name:
                    result[name] = result.get(name, 0) + 1

        return result

    def _parse_upgrades_string(self, text: str) -> List[str]:
        """
        Parse a string representation of upgrades.

        Args:
            text: String in format "Upgrade1, Upgrade2" or "Upgrade1 Upgrade2"

        Returns:
            List of upgrade names
        """
        if not text.strip():
            return []

        # Split by comma or space
        items = []
        for item in text.split(','):
            items.extend(item.split())

        # Clean up and filter empty items
        upgrades = [item.strip() for item in items if item.strip()]
        return upgrades

    def _refresh_waypoints_table(self):
        """
        Refresh the waypoints table to reflect the current waypoints list.

        Clears the table and repopulates it with data from the waypoints list.
        Uses signal blocking to prevent recursive updates.
        """
        if not self._is_initialized or not self.waypoints_table:
            return

        try:
            # Block signals to prevent recursive updates
            self.waypoints_table.blockSignals(True)

            # Clear the table
            self.waypoints_table.setRowCount(0)

            # Populate with waypoints data
            for i, waypoint in enumerate(self.waypoints):
                self.waypoints_table.insertRow(i)

                # Time column
                self.waypoints_table.setItem(
                    i, 0, QTableWidgetItem(f"{waypoint.time:.1f}"))

                # Supply column
                self.waypoints_table.setItem(
                    i, 1, QTableWidgetItem(str(waypoint.supply)))

                # Units column
                units_text = self._format_units_buildings(waypoint.units)
                self.waypoints_table.setItem(
                    i, 2, QTableWidgetItem(units_text))

                # Buildings column
                buildings_text = self._format_units_buildings(
                    waypoint.buildings)
                self.waypoints_table.setItem(
                    i, 3, QTableWidgetItem(buildings_text))

                # Upgrades column
                upgrades_text = self._format_upgrades(waypoint.upgrades)
                self.waypoints_table.setItem(
                    i, 4, QTableWidgetItem(upgrades_text))

        except Exception as e:
            print(f"Warning: Failed to refresh waypoints table: {e}")
            traceback.print_exc()
        finally:
            # Unblock signals
            self.waypoints_table.blockSignals(False)

    def _format_units_buildings(self, items: Dict[str, int]) -> str:
        """
        Format a dictionary of units or buildings into a display string.

        Args:
            items: Dictionary mapping names to counts

        Returns:
            Formatted string like "Zealot:2, Stalker:1"
        """
        if not items:
            return ""

        formatted_items = []
        for name, count in sorted(items.items()):
            if count == 1:
                formatted_items.append(name)
            else:
                formatted_items.append(f"{name}:{count}")

        return ", ".join(formatted_items)

    def _format_upgrades(self, upgrades: List[str]) -> str:
        """
        Format a list of upgrades into a display string.

        Args:
            upgrades: List of upgrade names

        Returns:
            Formatted string like "DarkTemplarBlink, Charge"
        """
        if not upgrades:
            return ""

        return ", ".join(sorted(upgrades))

    def get_data(self) -> Dict[str, Any]:
        """
        Get the waypoints configuration data.

        Returns:
            Dict[str, Any]: Dictionary containing:
                - waypoints: List of waypoint dictionaries with time, supply, units, buildings, and upgrades
        """
        waypoints_data = []
        for waypoint in self.waypoints:
            waypoint_dict = {
                "time": waypoint.time,
                "supply": waypoint.supply,
                "units": waypoint.units,  # Return as dictionary
                "buildings": waypoint.buildings,  # Return as dictionary
                "upgrades": waypoint.upgrades  # Return as list of strings
            }
            waypoints_data.append(waypoint_dict)

        return {"waypoints": waypoints_data}

    def set_data(self, data: Dict[str, Any]):
        """
        Set the waypoints configuration data.

        Args:
            data (Dict[str, Any]): Dictionary containing:
                - waypoints: List of waypoint dictionaries with time, supply, units, buildings, and upgrades

        Clears existing waypoints and populates with the new data.
        """
        if not self._is_initialized:
            return

        # Clear existing waypoints
        self.waypoints.clear()

        # Create waypoints from data
        waypoints_data = data.get("waypoints", [])
        for waypoint_data in waypoints_data:
            # Handle both dictionary and list formats for units and buildings
            units_data = waypoint_data.get("units", {})
            if isinstance(units_data, list):
                # List format: [{"name": "Zealot", "count": 5}, ...]
                units_dict = {unit["name"]: unit["count"]
                              for unit in units_data}
            else:
                # Dictionary format: {"Zealot": 5, "Stalker": 2}
                units_dict = units_data

            buildings_data = waypoint_data.get("buildings", {})
            if isinstance(buildings_data, list):
                # List format: [{"name": "Gateway", "count": 2}, ...]
                buildings_dict = {
                    building["name"]: building["count"] for building in buildings_data}
            else:
                # Dictionary format: {"Gateway": 2, "CyberneticsCore": 1}
                buildings_dict = buildings_data

            upgrades_data = waypoint_data.get("upgrades", [])
            if isinstance(upgrades_data, list) and upgrades_data and isinstance(upgrades_data[0], dict):
                # List format: [{"name": "Charge"}, ...]
                upgrades_list = [upgrade["name"] for upgrade in upgrades_data]
            else:
                # List format: ["Charge", "Blink"] or already strings
                upgrades_list = upgrades_data

            waypoint = SC2Waypoint(
                time=waypoint_data.get("time", 60.0),
                supply=waypoint_data.get("supply", 20),
                units=units_dict,
                buildings=buildings_dict,
                upgrades=upgrades_list
            )
            self.waypoints.append(waypoint)

        # Refresh the table
        self._refresh_waypoints_table()

    def clear(self):
        """
        Clear all waypoints configuration data.

        Removes all waypoints from the list and clears the table.
        """
        self.waypoints.clear()
        if self.waypoints_table:
            self.waypoints_table.setRowCount(0)

    def get_waypoints(self) -> List[SC2Waypoint]:
        """
        Get the list of SC2Waypoint objects.

        Returns:
            List[SC2Waypoint]: List of waypoint objects
        """
        return self.waypoints.copy()

    def set_waypoints(self, waypoints: List[SC2Waypoint]):
        """
        Set the list of SC2Waypoint objects.

        Args:
            waypoints: List of SC2Waypoint objects to set

        Replaces the current waypoints list and refreshes the table.
        """
        self.waypoints = waypoints.copy()
        self._refresh_waypoints_table()


class UpgradeDelegate(UnitBuildingDelegate):
    """Delegate for upgrade selection in waypoints table."""

    def __init__(self, version_name: str, race_name: str):
        super().__init__(version_name, race_name, True)  # Use units mode for upgrades

    def createEditor(self, parent, option, index):
        """Create a combo box editor for upgrade selection."""
        try:
            from PySide6.QtWidgets import QComboBox
            from ga_sc.data import get_research_list

            editor = QComboBox(parent)

            # Get available upgrades for the race
            try:
                upgrades = get_research_list(self._race_name)
                editor.addItems(upgrades)
            except Exception as e:
                print(
                    f"Warning: Failed to load upgrades for {self._race_name}: {e}")
                editor.addItem("Error loading upgrades")

            return editor
        except Exception as e:
            print(f"Warning: Failed to create upgrade editor: {e}")
            # Return a minimal fallback editor
            try:
                from PySide6.QtWidgets import QWidget, QComboBox
                fallback = QWidget(parent)
                combo = QComboBox(fallback)
                combo.addItem("Error loading data")
                return fallback
            except:
                return None


if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    w = WaypointsWidget()
    w.show()
    sys.exit(app.exec())
