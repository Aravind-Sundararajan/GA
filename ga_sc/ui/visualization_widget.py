"""
Build order visualization widget for timeline and resource graphs.
"""

from typing import Dict, List, Optional, Any
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
                               QLabel, QScrollArea, QFrame, QSplitter)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QPen, QBrush, QColor, QFont
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.axes import Axes
import numpy as np

from ga_sc.ui.base_widget import BaseWidget
from ga_sc.sc2.engine import SC2Engine
from ga_sc.sc2.command import SC2Command, CommandType


class BuildOrderVisualizationWidget(BaseWidget):
    """
    Widget for visualizing build orders with timeline, resources, and supply curves.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.sc2_engine: Optional[SC2Engine] = None
        self.build_order_data: List[Dict[str, Any]] = []
        self.resource_data: List[Dict[str, Any]] = []
        self.supply_data: List[Dict[str, Any]] = []

        # Matplotlib objects
        self.timeline_figure: Optional[Figure] = None
        self.timeline_canvas: Optional[FigureCanvas] = None
        self.timeline_ax: Optional[Axes] = None

        self.resources_figure: Optional[Figure] = None
        self.resources_canvas: Optional[FigureCanvas] = None
        self.resources_ax: Optional[Axes] = None

        self.supply_figure: Optional[Figure] = None
        self.supply_canvas: Optional[FigureCanvas] = None
        self.supply_ax: Optional[Axes] = None

        # Remove the direct _setup_ui() call - let initialize() handle it

    def __repr__(self) -> str:
        return f"BuildOrderVisualizationWidget()"

    def initialize(self) -> None:
        """Initialize the widget with UI and charts setup."""
        if not self._is_initialized:
            self._setup_ui()
            self._setup_charts()
            self._is_initialized = True

    def _setup_ui(self) -> None:
        """Setup the user interface."""
        # Create tab widget for different visualizations
        self.tab_widget = QTabWidget()
        self.main_layout.addWidget(self.tab_widget)

        # Timeline tab
        self.timeline_widget = self._create_timeline_widget()
        self.tab_widget.addTab(self.timeline_widget, "Timeline")

        # Resources tab
        self.resources_widget = self._create_resources_widget()
        self.tab_widget.addTab(self.resources_widget, "Resources")

        # Supply tab
        self.supply_widget = self._create_supply_widget()
        self.tab_widget.addTab(self.supply_widget, "Supply")

        # Summary tab
        self.summary_widget = self._create_summary_widget()
        self.tab_widget.addTab(self.summary_widget, "Summary")

    def _create_timeline_widget(self) -> QWidget:
        """Create the timeline visualization widget."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Timeline chart
        self.timeline_figure = Figure(figsize=(12, 8))
        self.timeline_canvas = FigureCanvas(self.timeline_figure)
        layout.addWidget(self.timeline_canvas)

        return widget

    def _create_resources_widget(self) -> QWidget:
        """Create the resources visualization widget."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Resources chart
        self.resources_figure = Figure(figsize=(12, 8))
        self.resources_canvas = FigureCanvas(self.resources_figure)
        layout.addWidget(self.resources_canvas)

        return widget

    def _create_supply_widget(self) -> QWidget:
        """Create the supply visualization widget."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Supply chart
        self.supply_figure = Figure(figsize=(12, 8))
        self.supply_canvas = FigureCanvas(self.supply_figure)
        layout.addWidget(self.supply_canvas)

        return widget

    def _create_summary_widget(self) -> QWidget:
        """Create the summary widget."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Summary information
        self.summary_label = QLabel("No build order data available")
        self.summary_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.summary_label)

        return widget

    def _setup_charts(self):
        """Setup the matplotlib charts."""
        # Timeline chart setup
        self.timeline_ax = self.timeline_figure.add_subplot(111)
        self.timeline_ax.set_title("Build Order Timeline")
        self.timeline_ax.set_xlabel("Time (seconds)")
        self.timeline_ax.set_ylabel("Commands")

        # Resources chart setup
        self.resources_ax = self.resources_figure.add_subplot(111)
        self.resources_ax.set_title("Resource Progression")
        self.resources_ax.set_xlabel("Time (seconds)")
        self.resources_ax.set_ylabel("Resources")

        # Supply chart setup
        self.supply_ax = self.supply_figure.add_subplot(111)
        self.supply_ax.set_title("Supply Progression")
        self.supply_ax.set_xlabel("Time (seconds)")
        self.supply_ax.set_ylabel("Supply")

    def set_build_order(self, sc2_engine: SC2Engine):
        """Set the build order data from SC2 engine."""
        self.sc2_engine = sc2_engine
        self._process_build_order_data()
        self._update_visualizations()

    def _process_build_order_data(self):
        """Process build order data for visualization."""
        if not self.sc2_engine:
            return

        self.build_order_data = []
        self.resource_data = []
        self.supply_data = []

        # Process commands
        for i, command in enumerate(self.sc2_engine.commands):
            command_info = {
                'index': i,
                'time': command.time,
                'type': command.command_type.value,
                'name': self._get_command_name(command),
                'color': self._get_command_color(command)
            }
            self.build_order_data.append(command_info)

        # Simulate resource progression
        self._simulate_resource_progression()

    def _get_command_name(self, command: SC2Command) -> str:
        """Get a human-readable name for the command."""
        if command.command_type == CommandType.BUILD_UNIT:
            return f"Build {command.data.get('unit_name', 'Unit')}"
        elif command.command_type == CommandType.BUILD_BUILDING:
            return f"Build {command.data.get('building_name', 'Building')}"
        elif command.command_type == CommandType.RESEARCH_UPGRADE:
            return f"Research {command.data.get('upgrade_name', 'Upgrade')}"
        else:
            return "Unknown Command"

    def _get_command_color(self, command: SC2Command) -> str:
        """Get color for command type."""
        if command.command_type == CommandType.BUILD_UNIT:
            return 'blue'
        elif command.command_type == CommandType.BUILD_BUILDING:
            return 'green'
        elif command.command_type == CommandType.RESEARCH_UPGRADE:
            return 'red'
        else:
            return 'gray'

    def _simulate_resource_progression(self):
        """Simulate resource progression over time."""
        if not self.sc2_engine:
            return

        # Create time points
        max_time = max([cmd.time for cmd in self.sc2_engine.commands]
                       ) if self.sc2_engine.commands else 300
        time_points = np.linspace(0, max_time, 100)

        # Simulate resource accumulation
        minerals = []
        gas = []
        supply = []

        base_minerals = 50
        base_gas = 0
        base_supply = 0

        for t in time_points:
            # Simple resource simulation
            mineral_income = 1.0  # minerals per second
            gas_income = 0.5      # gas per second
            supply_growth = 0.1   # supply per second

            current_minerals = base_minerals + mineral_income * t
            current_gas = base_gas + gas_income * t
            current_supply = base_supply + supply_growth * t

            # Subtract resources for commands executed before this time
            for command in self.sc2_engine.commands:
                if command.time <= t:
                    if command.command_type == CommandType.BUILD_UNIT:
                        current_minerals -= 100  # Simplified cost
                    elif command.command_type == CommandType.BUILD_BUILDING:
                        current_minerals -= 150  # Simplified cost
                    elif command.command_type == CommandType.RESEARCH_UPGRADE:
                        current_gas -= 100       # Simplified cost

            minerals.append(max(0, current_minerals))
            gas.append(max(0, current_gas))
            supply.append(current_supply)

        self.resource_data = {
            'time': time_points,
            'minerals': minerals,
            'gas': gas
        }

        self.supply_data = {
            'time': time_points,
            'supply': supply
        }

    def _update_visualizations(self):
        """Update all visualizations."""
        self._update_timeline()
        self._update_resources()
        self._update_supply()
        self._update_summary()

    def _update_timeline(self):
        """Update the timeline visualization."""
        self.timeline_ax.clear()

        if not self.build_order_data:
            self.timeline_ax.text(0.5, 0.5, 'No build order data',
                                  transform=self.timeline_ax.transAxes,
                                  ha='center', va='center')
            self.timeline_canvas.draw()
            return

        # Plot commands as horizontal bars
        y_positions = []
        colors = []

        for i, command in enumerate(self.build_order_data):
            y_positions.append(i)
            colors.append(command['color'])

            # Add command label
            self.timeline_ax.text(command['time'], i, command['name'],
                                  fontsize=8, va='center')

        # Create horizontal bars
        self.timeline_ax.barh(y_positions, [1] * len(y_positions),
                              left=[cmd['time']
                                    for cmd in self.build_order_data],
                              height=0.8, color=colors, alpha=0.7)

        self.timeline_ax.set_title("Build Order Timeline")
        self.timeline_ax.set_xlabel("Time (seconds)")
        self.timeline_ax.set_ylabel("Command Order")
        self.timeline_ax.grid(True, alpha=0.3)

        self.timeline_canvas.draw()

    def _update_resources(self):
        """Update the resources visualization."""
        self.resources_ax.clear()

        if not self.resource_data:
            self.resources_ax.text(0.5, 0.5, 'No resource data',
                                   transform=self.resources_ax.transAxes,
                                   ha='center', va='center')
            self.resources_canvas.draw()
            return

        # Plot resource curves
        self.resources_ax.plot(self.resource_data['time'], self.resource_data['minerals'],
                               label='Minerals', color='gold', linewidth=2)
        self.resources_ax.plot(self.resource_data['time'], self.resource_data['gas'],
                               label='Gas', color='cyan', linewidth=2)

        self.resources_ax.set_title("Resource Progression")
        self.resources_ax.set_xlabel("Time (seconds)")
        self.resources_ax.set_ylabel("Resources")
        self.resources_ax.legend()
        self.resources_ax.grid(True, alpha=0.3)

        self.resources_canvas.draw()

    def _update_supply(self):
        """Update the supply visualization."""
        self.supply_ax.clear()

        if not self.supply_data:
            self.supply_ax.text(0.5, 0.5, 'No supply data',
                                transform=self.supply_ax.transAxes,
                                ha='center', va='center')
            self.supply_canvas.draw()
            return

        # Plot supply curve
        self.supply_ax.plot(self.supply_data['time'], self.supply_data['supply'],
                            label='Supply', color='purple', linewidth=2)

        self.supply_ax.set_title("Supply Progression")
        self.supply_ax.set_xlabel("Time (seconds)")
        self.supply_ax.set_ylabel("Supply")
        self.supply_ax.legend()
        self.supply_ax.grid(True, alpha=0.3)

        self.supply_canvas.draw()

    def _update_summary(self):
        """Update the summary information."""
        if not self.build_order_data:
            self.summary_label.setText("No build order data available")
            return

        # Calculate summary statistics
        total_commands = len(self.build_order_data)
        total_time = max(
            [cmd['time'] for cmd in self.build_order_data]) if self.build_order_data else 0

        command_types = {}
        for cmd in self.build_order_data:
            cmd_type = cmd['type']
            command_types[cmd_type] = command_types.get(cmd_type, 0) + 1

        # Create summary text
        summary_text = f"""
        <h3>Build Order Summary</h3>
        <p><b>Total Commands:</b> {total_commands}</p>
        <p><b>Total Time:</b> {total_time:.1f} seconds</p>
        <p><b>Command Types:</b></p>
        <ul>
        """

        for cmd_type, count in command_types.items():
            summary_text += f"<li>{cmd_type}: {count}</li>"

        summary_text += "</ul>"

        self.summary_label.setText(summary_text)

    def clear(self):
        """Clear all visualizations."""
        self.build_order_data = []
        self.resource_data = []
        self.supply_data = []
        self._update_visualizations()


if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    w = BuildOrderVisualizationWidget()
    w.show()
    sys.exit(app.exec())
