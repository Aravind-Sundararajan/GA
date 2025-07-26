"""
Export widget for build order export functionality.
"""

from typing import Dict, List, Optional, Any
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
                               QLabel, QScrollArea, QFrame, QSplitter, QTextEdit,
                               QPushButton, QComboBox, QGroupBox, QFileDialog,
                               QMessageBox, QCheckBox, QSpinBox)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QPen, QBrush, QColor, QFont
import xml.etree.ElementTree as ET
from xml.dom import minidom

from ga_sc.ui.base_widget import BaseWidget
from ga_sc.SC2.engine import SC2Engine
from ga_sc.SC2.command import SC2Command, CommandType


class ExportWidget(BaseWidget):
    """
    Widget for exporting build orders in various formats.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.sc2_engine: Optional[SC2Engine] = None
        self.export_data: Dict[str, Any] = {}

        # UI elements
        self.format_combo: Optional[QComboBox] = None
        self.include_timestamps: Optional[QCheckBox] = None
        self.include_costs: Optional[QCheckBox] = None
        self.include_requirements: Optional[QCheckBox] = None
        self.preview_text: Optional[QTextEdit] = None
        self.preview_btn: Optional[QPushButton] = None
        self.export_btn: Optional[QPushButton] = None
        self.copy_btn: Optional[QPushButton] = None

        self._setup_ui()

    def __repr__(self) -> str:
        return f"ExportWidget(version={self._version}, race={self._race_name})"

    def _setup_ui(self) -> None:
        """Setup the user interface."""
        # Export options group
        options_group = QGroupBox("Export Options")
        options_layout = QVBoxLayout(options_group)

        # Format selection
        format_layout = QHBoxLayout()
        format_layout.addWidget(QLabel("Export Format:"))
        self.format_combo = QComboBox()
        self.format_combo.addItems(
            ["SC2Planner", "Text", "XML", "Copy to Clipboard"])
        self.format_combo.currentTextChanged.connect(self._on_format_changed)
        format_layout.addWidget(self.format_combo)
        format_layout.addStretch()
        options_layout.addLayout(format_layout)

        # Export options
        self.include_timestamps = QCheckBox("Include timestamps")
        self.include_timestamps.setChecked(True)
        options_layout.addWidget(self.include_timestamps)

        self.include_costs = QCheckBox("Include costs")
        self.include_costs.setChecked(True)
        options_layout.addWidget(self.include_costs)

        self.include_requirements = QCheckBox("Include requirements")
        self.include_requirements.setChecked(False)
        options_layout.addWidget(self.include_requirements)

        self.main_layout.addWidget(options_group)

        # Preview area
        preview_group = QGroupBox("Preview")
        preview_layout = QVBoxLayout(preview_group)

        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setMaximumHeight(300)
        preview_layout.addWidget(self.preview_text)

        self.main_layout.addWidget(preview_group)

        # Export buttons
        button_layout = QHBoxLayout()

        self.preview_btn = QPushButton("Preview")
        self.preview_btn.clicked.connect(self._preview_export)
        button_layout.addWidget(self.preview_btn)

        self.export_btn = QPushButton("Export")
        self.export_btn.clicked.connect(self._export_build_order)
        button_layout.addWidget(self.export_btn)

        self.copy_btn = QPushButton("Copy to Clipboard")
        self.copy_btn.clicked.connect(self._copy_to_clipboard)
        button_layout.addWidget(self.copy_btn)

        button_layout.addStretch()
        self.main_layout.addLayout(button_layout)

    def set_build_order(self, sc2_engine: SC2Engine):
        """Set the build order data for export."""
        self.sc2_engine = sc2_engine
        self._update_preview()

    def _on_format_changed(self):
        """Handle format selection change."""
        self._update_preview()

    def _preview_export(self):
        """Generate preview of the export."""
        self._update_preview()

    def _update_preview(self):
        """Update the preview text."""
        if not self.sc2_engine:
            self.preview_text.setPlainText("No build order data available")
            return

        format_type = self.format_combo.currentText()

        if format_type == "SC2Planner":
            content = self._export_sc2planner_format()
        elif format_type == "Text":
            content = self._export_text_format()
        elif format_type == "XML":
            content = self._export_xml_format()
        else:  # Copy to Clipboard
            content = self._export_text_format()  # Use text format for clipboard

        self.preview_text.setPlainText(content)

    def _export_build_order(self):
        """Export the build order to a file."""
        if not self.sc2_engine:
            QMessageBox.warning(self, "Export Error",
                                "No build order data available")
            return

        format_type = self.format_combo.currentText()

        # Get file extension based on format
        if format_type == "SC2Planner":
            file_filter = "SC2Planner Files (*.txt);;All Files (*)"
            default_extension = ".txt"
        elif format_type == "Text":
            file_filter = "Text Files (*.txt);;All Files (*)"
            default_extension = ".txt"
        elif format_type == "XML":
            file_filter = "XML Files (*.xml);;All Files (*)"
            default_extension = ".xml"
        else:
            file_filter = "Text Files (*.txt);;All Files (*)"
            default_extension = ".txt"

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Build Order", f"build_order{default_extension}", file_filter
        )

        if file_path:
            try:
                if format_type == "SC2Planner":
                    content = self._export_sc2planner_format()
                elif format_type == "Text":
                    content = self._export_text_format()
                elif format_type == "XML":
                    content = self._export_xml_format()
                else:
                    content = self._export_text_format()

                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)

                QMessageBox.information(self, "Export Success",
                                        f"Build order exported successfully to {file_path}")

            except Exception as e:
                QMessageBox.critical(self, "Export Error",
                                     f"Failed to export build order: {e}")

    def _copy_to_clipboard(self):
        """Copy the build order to clipboard."""
        if not self.sc2_engine:
            QMessageBox.warning(self, "Copy Error",
                                "No build order data available")
            return

        content = self.preview_text.toPlainText()

        from PySide6.QtGui import QGuiApplication
        clipboard = QGuiApplication.clipboard()
        clipboard.setText(content)

        QMessageBox.information(self, "Copy Success",
                                "Build order copied to clipboard")

    def _export_sc2planner_format(self) -> str:
        """Export in SC2Planner format."""
        if not self.sc2_engine or not self.sc2_engine.commands:
            return "No build order data available"

        lines = []
        lines.append("# Build Order Export")
        lines.append(f"# Generated by SpearOfAdun")
        lines.append("")

        for i, command in enumerate(self.sc2_engine.commands):
            line_parts = []

            # Add timestamp if enabled
            if self.include_timestamps.isChecked():
                line_parts.append(f"{command.time:.1f}")

            # Add command name
            if command.command_type == CommandType.BUILD_UNIT:
                unit_name = command.data.get('unit_name', 'Unknown Unit')
                line_parts.append(f"Build {unit_name}")
            elif command.command_type == CommandType.BUILD_BUILDING:
                building_name = command.data.get(
                    'building_name', 'Unknown Building')
                line_parts.append(f"Build {building_name}")
            elif command.command_type == CommandType.RESEARCH_UPGRADE:
                upgrade_name = command.data.get(
                    'upgrade_name', 'Unknown Upgrade')
                line_parts.append(f"Research {upgrade_name}")
            else:
                line_parts.append("Unknown Command")

            # Add costs if enabled
            if self.include_costs.isChecked():
                costs = self._get_command_costs(command)
                if costs:
                    line_parts.append(
                        f"({costs['minerals']}m {costs['gas']}g)")

            lines.append(" ".join(line_parts))

        return "\n".join(lines)

    def _export_text_format(self) -> str:
        """Export in plain text format."""
        if not self.sc2_engine or not self.sc2_engine.commands:
            return "No build order data available"

        lines = []
        lines.append("Build Order Export")
        lines.append("=" * 50)
        lines.append(f"Total Commands: {len(self.sc2_engine.commands)}")
        lines.append(
            f"Total Time: {max([cmd.time for cmd in self.sc2_engine.commands]):.1f}s")
        lines.append("")

        # Command summary
        command_types: Dict[str, int] = {}
        for cmd in self.sc2_engine.commands:
            cmd_type = cmd.command_type.value
            command_types[cmd_type] = command_types.get(cmd_type, 0) + 1

        lines.append("Command Summary:")
        for cmd_type, count in command_types.items():
            lines.append(f"  {cmd_type}: {count}")
        lines.append("")

        # Detailed commands
        lines.append("Detailed Commands:")
        lines.append("-" * 30)

        for i, command in enumerate(self.sc2_engine.commands):
            line_parts = [f"{i+1:2d}."]

            # Add timestamp if enabled
            if self.include_timestamps.isChecked():
                line_parts.append(f"[{command.time:6.1f}s]")

            # Add command details
            if command.command_type == CommandType.BUILD_UNIT:
                unit_name = command.data.get('unit_name', 'Unknown Unit')
                line_parts.append(f"Build {unit_name}")
            elif command.command_type == CommandType.BUILD_BUILDING:
                building_name = command.data.get(
                    'building_name', 'Unknown Building')
                line_parts.append(f"Build {building_name}")
            elif command.command_type == CommandType.RESEARCH_UPGRADE:
                upgrade_name = command.data.get(
                    'upgrade_name', 'Unknown Upgrade')
                line_parts.append(f"Research {upgrade_name}")
            else:
                line_parts.append("Unknown Command")

            # Add costs if enabled
            if self.include_costs.isChecked():
                costs = self._get_command_costs(command)
                if costs:
                    line_parts.append(
                        f"({costs['minerals']}m {costs['gas']}g)")

            # Add requirements if enabled
            if self.include_requirements.isChecked():
                requirements = self._get_command_requirements(command)
                if requirements:
                    line_parts.append(f"[Requires: {requirements}]")

            lines.append(" ".join(line_parts))

        return "\n".join(lines)

    def _export_xml_format(self) -> str:
        """Export in XML format."""
        if not self.sc2_engine:
            return "No build order data available"

        # Create XML structure
        root = ET.Element("SpearOfAdunBuildOrder")

        # Add metadata
        metadata = ET.SubElement(root, "metadata")
        ET.SubElement(metadata, "version").text = "1.0"
        ET.SubElement(metadata, "total_commands").text = str(
            len(self.sc2_engine.commands))
        if self.sc2_engine.commands:
            ET.SubElement(metadata, "total_time").text = str(
                max([cmd.time for cmd in self.sc2_engine.commands]))

        # Add commands
        commands_elem = ET.SubElement(root, "commands")

        for i, command in enumerate(self.sc2_engine.commands):
            cmd_elem = ET.SubElement(commands_elem, "command")
            cmd_elem.set("index", str(i))
            cmd_elem.set("time", str(command.time))
            cmd_elem.set("type", command.command_type.value)

            # Add command-specific data
            if command.command_type == CommandType.BUILD_UNIT:
                ET.SubElement(cmd_elem, "unit_name").text = command.data.get(
                    'unit_name', '')
            elif command.command_type == CommandType.BUILD_BUILDING:
                ET.SubElement(cmd_elem, "building_name").text = command.data.get(
                    'building_name', '')
            elif command.command_type == CommandType.RESEARCH_UPGRADE:
                ET.SubElement(cmd_elem, "upgrade_name").text = command.data.get(
                    'upgrade_name', '')

            # Add costs if enabled
            if self.include_costs.isChecked():
                costs = self._get_command_costs(command)
                if costs:
                    costs_elem = ET.SubElement(cmd_elem, "costs")
                    ET.SubElement(costs_elem, "minerals").text = str(
                        costs['minerals'])
                    ET.SubElement(costs_elem, "gas").text = str(costs['gas'])

            # Add requirements if enabled
            if self.include_requirements.isChecked():
                requirements = self._get_command_requirements(command)
                if requirements:
                    ET.SubElement(cmd_elem, "requirements").text = requirements

        # Format XML
        rough_string = ET.tostring(root, 'unicode')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ")

    def _get_command_costs(self, command: SC2Command) -> Optional[Dict[str, int]]:
        """Get the costs for a command."""
        if command.command_type == CommandType.BUILD_UNIT:
            unit_name = command.data.get('unit_name', '')
            # Simplified cost lookup
            costs = {
                'Probe': {'minerals': 50, 'gas': 0},
                'Zealot': {'minerals': 100, 'gas': 0},
                'Stalker': {'minerals': 125, 'gas': 50},
                'Adept': {'minerals': 100, 'gas': 25},
                'Sentry': {'minerals': 50, 'gas': 100},
                'Marine': {'minerals': 50, 'gas': 0},
                'Marauder': {'minerals': 100, 'gas': 25},
                'Zergling': {'minerals': 25, 'gas': 0},
                'Roach': {'minerals': 75, 'gas': 25}
            }
            return costs.get(unit_name, {'minerals': 100, 'gas': 0})

        elif command.command_type == CommandType.BUILD_BUILDING:
            building_name = command.data.get('building_name', '')
            # Simplified cost lookup
            costs = {
                'Pylon': {'minerals': 100, 'gas': 0},
                'Gateway': {'minerals': 150, 'gas': 0},
                'CyberneticsCore': {'minerals': 150, 'gas': 0},
                'Forge': {'minerals': 150, 'gas': 0},
                'CommandCenter': {'minerals': 400, 'gas': 0},
                'Barracks': {'minerals': 150, 'gas': 0},
                'Hatchery': {'minerals': 300, 'gas': 0},
                'SpawningPool': {'minerals': 200, 'gas': 0}
            }
            return costs.get(building_name, {'minerals': 150, 'gas': 0})

        elif command.command_type == CommandType.RESEARCH_UPGRADE:
            upgrade_name = command.data.get('upgrade_name', '')
            # Simplified cost lookup
            costs = {
                'Charge': {'minerals': 100, 'gas': 100},
                'Blink': {'minerals': 150, 'gas': 150},
                'ThermalLance': {'minerals': 150, 'gas': 150},
                'StimPack': {'minerals': 100, 'gas': 100},
                'CombatShield': {'minerals': 100, 'gas': 100},
                'MetabolicBoost': {'minerals': 100, 'gas': 100}
            }
            return costs.get(upgrade_name, {'minerals': 100, 'gas': 100})

        return None

    def _get_command_requirements(self, command: SC2Command) -> Optional[str]:
        """Get the requirements for a command."""
        if command.command_type == CommandType.BUILD_UNIT:
            unit_name = command.data.get('unit_name', '')
            # Simplified requirements lookup
            requirements = {
                'Zealot': 'Gateway',
                'Stalker': 'CyberneticsCore',
                'Adept': 'CyberneticsCore',
                'Sentry': 'CyberneticsCore',
                'Marauder': 'Barracks',
                'Roach': 'SpawningPool'
            }
            return requirements.get(unit_name, '')

        elif command.command_type == CommandType.BUILD_BUILDING:
            building_name = command.data.get('building_name', '')
            # Simplified requirements lookup
            requirements = {
                'Gateway': 'Pylon',
                'CyberneticsCore': 'Gateway',
                'Forge': 'Gateway',
                'Barracks': 'CommandCenter',
                'SpawningPool': 'Hatchery'
            }
            return requirements.get(building_name, '')

        elif command.command_type == CommandType.RESEARCH_UPGRADE:
            upgrade_name = command.data.get('upgrade_name', '')
            # Simplified requirements lookup
            requirements = {
                'Charge': 'Forge',
                'Blink': 'CyberneticsCore',
                'ThermalLance': 'CyberneticsCore',
                'StimPack': 'Barracks',
                'CombatShield': 'Barracks',
                'MetabolicBoost': 'SpawningPool'
            }
            return requirements.get(upgrade_name, '')

        return None

    def clear(self):
        """Clear the export data."""
        self.sc2_engine = None
        self.preview_text.clear()


if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    w = ExportWidget()
    w.show()
    sys.exit(app.exec())
