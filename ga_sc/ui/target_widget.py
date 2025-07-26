"""
Target widget for SpearOfAdun application.
Handles target configuration for build orders.
"""

from typing import Dict, Any, Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QFormLayout, QTableWidget,
    QTableWidgetItem, QPushButton, QComboBox, QSpinBox, QAbstractItemView
)
from PySide6.QtCore import Qt

from ga_sc.ui.base_widget import BaseWidget
from ga_sc.ui.delegates import UnitBuildingDelegate


class TargetWidget(BaseWidget):
    """Widget for managing target configuration."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.units_table: Optional[QTableWidget] = None
        self.buildings_table: Optional[QTableWidget] = None
        self.upgrades_table: Optional[QTableWidget] = None
        self.add_unit_btn: Optional[QPushButton] = None
        self.remove_unit_btn: Optional[QPushButton] = None
        self.add_building_btn: Optional[QPushButton] = None
        self.remove_building_btn: Optional[QPushButton] = None
        self.add_upgrade_btn: Optional[QPushButton] = None
        self.remove_upgrade_btn: Optional[QPushButton] = None

        # Target configuration
        self.target_time_spin: Optional[QSpinBox] = None
        self.target_supply_spin: Optional[QSpinBox] = None

        # Remove the direct _setup_ui() call - let initialize() handle it

    def __repr__(self) -> str:
        return f"TargetWidget(version={self._version}, race={self._race_name})"

    def _setup_ui(self) -> None:
        """
        Setup the target configuration UI.

        Creates the target configuration group with time and supply spinboxes,
        units table with add/remove buttons, buildings table with add/remove buttons,
        and upgrades table with add/remove buttons.
        Sets up delegates for unit/building/upgrade selection.
        """
        # Target configuration group
        target_group = QGroupBox("Target Configuration")
        target_form = QFormLayout(target_group)

        self.target_time_spin = QSpinBox()
        self.target_time_spin.setRange(0, 10000)
        self.target_time_spin.setValue(600)
        self.target_time_spin.setSuffix(" seconds")

        self.target_supply_spin = QSpinBox()
        self.target_supply_spin.setRange(0, 200)
        self.target_supply_spin.setValue(100)
        self.target_supply_spin.setSuffix(" supply")

        target_form.addRow("Target Time:", self.target_time_spin)
        target_form.addRow("Target Supply:", self.target_supply_spin)

        self.main_layout.addWidget(target_group)

        # Units group
        units_group = QGroupBox("Target Units")
        units_layout = QVBoxLayout(units_group)

        # Units table
        self.units_table = QTableWidget()
        self.units_table.setColumnCount(2)
        self.units_table.setHorizontalHeaderLabels(["Unit", "Count"])
        self.units_table.setRowCount(0)

        # Set up delegates for the units table
        self._update_table_delegates()

        # Make the table editable
        self.units_table.setEditTriggers(
            QAbstractItemView.EditTrigger.DoubleClicked | QAbstractItemView.EditTrigger.EditKeyPressed)

        # Add/Remove unit buttons
        units_btn_layout = QHBoxLayout()
        self.add_unit_btn = QPushButton("Add Unit")
        self.add_unit_btn.clicked.connect(self._add_unit)
        self.remove_unit_btn = QPushButton("Remove Unit")
        self.remove_unit_btn.clicked.connect(self._remove_unit)

        units_btn_layout.addWidget(self.add_unit_btn)
        units_btn_layout.addWidget(self.remove_unit_btn)
        units_btn_layout.addStretch()

        units_layout.addWidget(self.units_table)
        units_layout.addLayout(units_btn_layout)

        # Buildings group
        buildings_group = QGroupBox("Target Buildings")
        buildings_layout = QVBoxLayout(buildings_group)

        # Buildings table
        self.buildings_table = QTableWidget()
        self.buildings_table.setColumnCount(2)
        self.buildings_table.setHorizontalHeaderLabels(["Building", "Count"])
        self.buildings_table.setRowCount(0)

        # Make the table editable
        self.buildings_table.setEditTriggers(
            QAbstractItemView.EditTrigger.DoubleClicked | QAbstractItemView.EditTrigger.EditKeyPressed)

        # Add/Remove building buttons
        buildings_btn_layout = QHBoxLayout()
        self.add_building_btn = QPushButton("Add Building")
        self.add_building_btn.clicked.connect(self._add_building)
        self.remove_building_btn = QPushButton("Remove Building")
        self.remove_building_btn.clicked.connect(self._remove_building)

        buildings_btn_layout.addWidget(self.add_building_btn)
        buildings_btn_layout.addWidget(self.remove_building_btn)
        buildings_btn_layout.addStretch()

        buildings_layout.addWidget(self.buildings_table)
        buildings_layout.addLayout(buildings_btn_layout)

        # Upgrades group
        upgrades_group = QGroupBox("Target Upgrades")
        upgrades_layout = QVBoxLayout(upgrades_group)

        # Upgrades table
        self.upgrades_table = QTableWidget()
        self.upgrades_table.setColumnCount(1)
        self.upgrades_table.setHorizontalHeaderLabels(["Upgrade"])
        self.upgrades_table.setRowCount(0)

        # Make the table editable
        self.upgrades_table.setEditTriggers(
            QAbstractItemView.EditTrigger.DoubleClicked | QAbstractItemView.EditTrigger.EditKeyPressed)

        # Add/Remove upgrade buttons
        upgrades_btn_layout = QHBoxLayout()
        self.add_upgrade_btn = QPushButton("Add Upgrade")
        self.add_upgrade_btn.clicked.connect(self._add_upgrade)
        self.remove_upgrade_btn = QPushButton("Remove Upgrade")
        self.remove_upgrade_btn.clicked.connect(self._remove_upgrade)

        upgrades_btn_layout.addWidget(self.add_upgrade_btn)
        upgrades_btn_layout.addWidget(self.remove_upgrade_btn)
        upgrades_btn_layout.addStretch()

        upgrades_layout.addWidget(self.upgrades_table)
        upgrades_layout.addLayout(upgrades_btn_layout)

        self.main_layout.addWidget(units_group)
        self.main_layout.addWidget(buildings_group)
        self.main_layout.addWidget(upgrades_group)
        self.main_layout.addStretch()

    def _update_table_delegates(self):
        """
        Update the table delegates based on current version and race.

        Sets up combo box delegates for unit, building, and upgrade selection
        based on the current SC2 version and selected race.
        """
        if hasattr(self, 'units_table') and self.units_table is not None:
            try:
                # Check if version and race are set
                if self._version is None or self._race_name is None:
                    return

                # Units table - Unit column (column 0)
                self.units_table.setItemDelegateForColumn(
                    0, UnitBuildingDelegate(self._version.name, self._race_name, True))
            except Exception as e:
                print(f"Warning: Failed to update units table delegates: {e}")

        if hasattr(self, 'buildings_table') and self.buildings_table is not None:
            try:
                # Check if version and race are set
                if self._version is None or self._race_name is None:
                    return

                # Buildings table - Building column (column 0)
                self.buildings_table.setItemDelegateForColumn(
                    0, UnitBuildingDelegate(self._version.name, self._race_name, False))
            except Exception as e:
                print(
                    f"Warning: Failed to update buildings table delegates: {e}")

        if hasattr(self, 'upgrades_table') and self.upgrades_table is not None:
            try:
                # Check if version and race are set
                if self._version is None or self._race_name is None:
                    return

                # Upgrades table - Upgrade column (column 0)
                self.upgrades_table.setItemDelegateForColumn(
                    0, UpgradeDelegate(self._version.name, self._race_name))
            except Exception as e:
                print(
                    f"Warning: Failed to update upgrades table delegates: {e}")

    def _on_version_changed(self):
        """
        Handle SC2 version changes.

        Updates the table delegates when the SC2 version changes
        to reflect the new version's available units, buildings, and upgrades.
        """
        if self._is_initialized:
            self._update_table_delegates()

    def _on_race_changed(self):
        """
        Handle race selection changes.

        Updates the table delegates when the race changes
        to reflect the new race's available units, buildings, and upgrades.
        """
        if self._is_initialized:
            self._update_table_delegates()

    def _add_unit(self):
        """
        Add a new unit to the units table.

        Inserts a new row with empty unit name and count of 1,
        then emits the data_changed signal.
        """
        if not self._is_initialized or not self.units_table:
            return

        row = self.units_table.rowCount()
        self.units_table.insertRow(row)

        # Add empty items
        self.units_table.setItem(row, 0, QTableWidgetItem(""))
        self.units_table.setItem(row, 1, QTableWidgetItem("1"))

        self.data_changed.emit()

    def _remove_unit(self):
        """
        Remove the selected unit from the units table.

        Removes the currently selected row from the units table
        and emits the data_changed signal.
        """
        if not self._is_initialized or not self.units_table:
            return

        current_row = self.units_table.currentRow()
        if current_row >= 0:
            self.units_table.removeRow(current_row)
            self.data_changed.emit()

    def _add_building(self):
        """
        Add a new building to the buildings table.

        Inserts a new row with empty building name and count of 1,
        then emits the data_changed signal.
        """
        if not self._is_initialized or not self.buildings_table:
            return

        row = self.buildings_table.rowCount()
        self.buildings_table.insertRow(row)

        # Add empty items
        self.buildings_table.setItem(row, 0, QTableWidgetItem(""))
        self.buildings_table.setItem(row, 1, QTableWidgetItem("1"))

        self.data_changed.emit()

    def _remove_building(self):
        """
        Remove the selected building from the buildings table.

        Removes the currently selected row from the buildings table
        and emits the data_changed signal.
        """
        if not self._is_initialized or not self.buildings_table:
            return

        current_row = self.buildings_table.currentRow()
        if current_row >= 0:
            self.buildings_table.removeRow(current_row)
            self.data_changed.emit()

    def _add_upgrade(self):
        """
        Add a new upgrade to the upgrades table.

        Inserts a new row with empty upgrade name,
        then emits the data_changed signal.
        """
        if not self._is_initialized or not self.upgrades_table:
            return

        row = self.upgrades_table.rowCount()
        self.upgrades_table.insertRow(row)

        # Add empty item
        self.upgrades_table.setItem(row, 0, QTableWidgetItem(""))

        self.data_changed.emit()

    def _remove_upgrade(self):
        """
        Remove the selected upgrade from the upgrades table.

        Removes the currently selected row from the upgrades table
        and emits the data_changed signal.
        """
        if not self._is_initialized or not self.upgrades_table:
            return

        current_row = self.upgrades_table.currentRow()
        if current_row >= 0:
            self.upgrades_table.removeRow(current_row)
            self.data_changed.emit()

    def get_data(self) -> Dict[str, Any]:
        """
        Get the target configuration data.

        Returns:
            Dict[str, Any]: Dictionary containing:
                - target_time: Target completion time in seconds
                - target_supply: Target supply count
                - units: List of target units with names and counts
                - buildings: List of target buildings with names and counts
                - upgrades: List of target upgrades with names
        """
        units = []
        for row in range(self.units_table.rowCount() if self.units_table else 0):
            unit_item = self.units_table.item(row, 0)
            count_item = self.units_table.item(row, 1)
            if unit_item and count_item:
                unit_name = unit_item.text()
                try:
                    count = int(count_item.text())
                    if unit_name and count > 0:
                        units.append({"name": unit_name, "count": count})
                except ValueError:
                    pass

        buildings = []
        for row in range(self.buildings_table.rowCount() if self.buildings_table else 0):
            building_item = self.buildings_table.item(row, 0)
            count_item = self.buildings_table.item(row, 1)
            if building_item and count_item:
                building_name = building_item.text()
                try:
                    count = int(count_item.text())
                    if building_name and count > 0:
                        buildings.append(
                            {"name": building_name, "count": count})
                except ValueError:
                    pass

        upgrades = []
        for row in range(self.upgrades_table.rowCount() if self.upgrades_table else 0):
            upgrade_item = self.upgrades_table.item(row, 0)
            if upgrade_item:
                upgrade_name = upgrade_item.text()
                if upgrade_name:
                    upgrades.append({"name": upgrade_name})

        return {
            "target_time": self.target_time_spin.value() if self.target_time_spin else 600,
            "target_supply": self.target_supply_spin.value() if self.target_supply_spin else 100,
            "units": units,
            "buildings": buildings,
            "upgrades": upgrades
        }

    def set_data(self, data: Dict[str, Any]):
        """
        Set the target configuration data.

        Args:
            data (Dict[str, Any]): Dictionary containing:
                - target_time: Target completion time in seconds
                - target_supply: Target supply count
                - units: List of target units with names and counts
                - buildings: List of target buildings with names and counts
                - upgrades: List of target upgrades with names

        Clears existing data and populates the UI with the new data.
        """
        if not self._is_initialized:
            return

        # Clear existing data
        if self.units_table:
            self.units_table.setRowCount(0)
        if self.buildings_table:
            self.buildings_table.setRowCount(0)
        if self.upgrades_table:
            self.upgrades_table.setRowCount(0)

        # Set target configuration
        if self.target_time_spin:
            self.target_time_spin.setValue(data.get("target_time", 600))
        if self.target_supply_spin:
            self.target_supply_spin.setValue(data.get("target_supply", 100))

        # Set units data
        units_data = data.get("units", [])
        for unit_data in units_data:
            if self.units_table:
                row = self.units_table.rowCount()
                self.units_table.insertRow(row)
                self.units_table.setItem(
                    row, 0, QTableWidgetItem(unit_data.get("name", "")))
                self.units_table.setItem(row, 1, QTableWidgetItem(
                    str(unit_data.get("count", 1))))

        # Set buildings data
        buildings_data = data.get("buildings", [])
        for building_data in buildings_data:
            if self.buildings_table:
                row = self.buildings_table.rowCount()
                self.buildings_table.insertRow(row)
                self.buildings_table.setItem(
                    row, 0, QTableWidgetItem(building_data.get("name", "")))
                self.buildings_table.setItem(row, 1, QTableWidgetItem(
                    str(building_data.get("count", 1))))

        # Set upgrades data
        upgrades_data = data.get("upgrades", [])
        for upgrade_data in upgrades_data:
            if self.upgrades_table:
                row = self.upgrades_table.rowCount()
                self.upgrades_table.insertRow(row)
                self.upgrades_table.setItem(
                    row, 0, QTableWidgetItem(upgrade_data.get("name", "")))

    def clear(self):
        """
        Clear all target configuration data.

        Removes all rows from the units, buildings, and upgrades tables,
        effectively clearing all target configuration.
        """
        if self.units_table:
            self.units_table.setRowCount(0)
        if self.buildings_table:
            self.buildings_table.setRowCount(0)
        if self.upgrades_table:
            self.upgrades_table.setRowCount(0)


class UpgradeDelegate(UnitBuildingDelegate):
    """Delegate for upgrade selection in tables."""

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
    w = TargetWidget()
    w.show()
    sys.exit(app.exec())
