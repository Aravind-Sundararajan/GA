"""
Build order comparison widget for side-by-side analysis.
"""

from typing import Dict, List, Optional, Any
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
                               QLabel, QScrollArea, QFrame, QSplitter, QTableWidget,
                               QTableWidgetItem, QPushButton, QComboBox, QGroupBox)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QPen, QBrush, QColor, QFont
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.axes import Axes
import numpy as np

from ga_sc.ui.base_widget import BaseWidget
from ga_sc.SC2.engine import SC2Engine
from ga_sc.SC2.command import SC2Command, CommandType


class BuildOrderComparisonWidget(BaseWidget):
    """
    Widget for comparing multiple build orders side-by-side.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.build_orders: Dict[str, SC2Engine] = {}  # name -> SC2Engine
        self.comparison_data: List[Dict[str, Any]] = []

        # UI elements
        self.add_btn: Optional[QPushButton] = None
        self.remove_btn: Optional[QPushButton] = None
        self.clear_btn: Optional[QPushButton] = None
        self.tab_widget: Optional[QTabWidget] = None
        self.metrics_table: Optional[QTableWidget] = None

        # Matplotlib objects
        self.timeline_figure: Optional[Figure] = None
        self.timeline_canvas: Optional[FigureCanvas] = None
        self.timeline_ax: Optional[Axes] = None

        self.performance_figure: Optional[Figure] = None
        self.performance_canvas: Optional[FigureCanvas] = None
        self.performance_ax: Optional[Axes] = None

        self._setup_ui()
        self._setup_charts()

    def __repr__(self) -> str:
        return f"BuildOrderComparisonWidget(version={self._version}, race={self._race_name})"

    def _setup_ui(self) -> None:
        """Setup the user interface."""
        # Control panel
        control_layout = QHBoxLayout()

        # Add build order button
        self.add_btn = QPushButton("Add Build Order")
        self.add_btn.clicked.connect(self._add_build_order)
        control_layout.addWidget(self.add_btn)

        # Remove build order button
        self.remove_btn = QPushButton("Remove Build Order")
        self.remove_btn.clicked.connect(self._remove_build_order)
        control_layout.addWidget(self.remove_btn)

        # Clear all button
        self.clear_btn = QPushButton("Clear All")
        self.clear_btn.clicked.connect(self._clear_all)
        control_layout.addWidget(self.clear_btn)

        control_layout.addStretch()
        self.main_layout.addLayout(control_layout)

        # Create tab widget for different comparison views
        self.tab_widget = QTabWidget()
        self.main_layout.addWidget(self.tab_widget)

        # Metrics comparison tab
        self.metrics_widget = self._create_metrics_widget()
        self.tab_widget.addTab(self.metrics_widget, "Metrics Comparison")

        # Timeline comparison tab
        self.timeline_widget = self._create_timeline_widget()
        self.tab_widget.addTab(self.timeline_widget, "Timeline Comparison")

        # Performance comparison tab
        self.performance_widget = self._create_performance_widget()
        self.tab_widget.addTab(self.performance_widget,
                               "Performance Comparison")

    def _create_metrics_widget(self) -> QWidget:
        """Create the metrics comparison widget."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Metrics table
        self.metrics_table = QTableWidget()
        layout.addWidget(self.metrics_table)

        return widget

    def _create_timeline_widget(self) -> QWidget:
        """Create the timeline comparison widget."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Timeline comparison chart
        self.timeline_figure = Figure(figsize=(12, 8))
        self.timeline_canvas = FigureCanvas(self.timeline_figure)
        layout.addWidget(self.timeline_canvas)

        return widget

    def _create_performance_widget(self) -> QWidget:
        """Create the performance comparison widget."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Performance comparison chart
        self.performance_figure = Figure(figsize=(12, 8))
        self.performance_canvas = FigureCanvas(self.performance_figure)
        layout.addWidget(self.performance_canvas)

        return widget

    def _setup_charts(self):
        """Setup the matplotlib charts."""
        # Timeline comparison chart setup
        self.timeline_ax = self.timeline_figure.add_subplot(111)
        self.timeline_ax.set_title("Build Order Timeline Comparison")
        self.timeline_ax.set_xlabel("Time (seconds)")
        self.timeline_ax.set_ylabel("Commands")

        # Performance comparison chart setup
        self.performance_ax = self.performance_figure.add_subplot(111)
        self.performance_ax.set_title("Performance Metrics Comparison")
        self.performance_ax.set_xlabel("Build Orders")
        self.performance_ax.set_ylabel("Score")

    def add_build_order(self, name: str, sc2_engine: SC2Engine):
        """Add a build order for comparison."""
        self.build_orders[name] = sc2_engine
        self._update_comparison_data()
        self._update_visualizations()

    def remove_build_order(self, name: str):
        """Remove a build order from comparison."""
        if name in self.build_orders:
            del self.build_orders[name]
            self._update_comparison_data()
            self._update_visualizations()

    def clear_all(self):
        """Clear all build orders."""
        self.build_orders.clear()
        self._update_comparison_data()
        self._update_visualizations()

    def _add_build_order(self):
        """Handle add build order button click."""
        # This would typically open a file dialog or show a selection dialog
        # For now, we'll just show a placeholder
        QLabel("Add build order functionality would be implemented here")

    def _remove_build_order(self):
        """Handle remove build order button click."""
        if self.build_orders:
            # Remove the first build order (in a real implementation, you'd show a selection dialog)
            first_name = list(self.build_orders.keys())[0]
            self.remove_build_order(first_name)

    def _clear_all(self):
        """Handle clear all button click."""
        self.clear_all()

    def _update_comparison_data(self):
        """Update the comparison data from all build orders."""
        self.comparison_data = []

        for name, engine in self.build_orders.items():
            data = self._analyze_build_order(name, engine)
            self.comparison_data.append(data)

    def _analyze_build_order(self, name: str, engine: SC2Engine) -> Dict[str, Any]:
        """Analyze a build order and extract metrics."""
        if not engine.commands:
            return {
                'name': name,
                'total_commands': 0,
                'total_time': 0,
                'command_types': {},
                'fitness': 0.0,
                'apm': 0.0,
                'resource_efficiency': 0.0
            }

        # Basic metrics
        total_commands = len(engine.commands)
        total_time = max([cmd.time for cmd in engine.commands]
                         ) if engine.commands else 0

        # Command type analysis
        command_types: Dict[str, int] = {}
        for cmd in engine.commands:
            cmd_type = cmd.command_type.value
            command_types[cmd_type] = command_types.get(cmd_type, 0) + 1

        # Calculate APM
        apm = (total_commands / total_time * 60) if total_time > 0 else 0

        # Calculate fitness (if available)
        fitness = 0.0
        if hasattr(engine, '_calculate_fitness'):
            fitness = engine._calculate_fitness()

        # Calculate resource efficiency (simplified)
        resource_efficiency = self._calculate_resource_efficiency(engine)

        return {
            'name': name,
            'total_commands': total_commands,
            'total_time': total_time,
            'command_types': command_types,
            'fitness': fitness,
            'apm': apm,
            'resource_efficiency': resource_efficiency,
            'commands': engine.commands
        }

    def _calculate_resource_efficiency(self, engine: SC2Engine) -> float:
        """Calculate resource efficiency score."""
        if not engine.commands:
            return 0.0

        # Simplified resource efficiency calculation
        # In a real implementation, this would analyze resource spending patterns
        total_commands = len(engine.commands)
        build_commands = sum(1 for cmd in engine.commands
                             if cmd.command_type in [CommandType.BUILD_UNIT, CommandType.BUILD_BUILDING])

        # Efficiency based on ratio of productive commands
        efficiency = build_commands / total_commands if total_commands > 0 else 0
        return efficiency * 100

    def _update_visualizations(self):
        """Update all comparison visualizations."""
        self._update_metrics_table()
        self._update_timeline_comparison()
        self._update_performance_comparison()

    def _update_metrics_table(self):
        """Update the metrics comparison table."""
        if not self.comparison_data:
            self.metrics_table.setRowCount(0)
            self.metrics_table.setColumnCount(0)
            return

        # Set up table headers
        headers = ['Build Order', 'Total Commands', 'Total Time',
                   'APM', 'Fitness', 'Resource Efficiency']
        self.metrics_table.setColumnCount(len(headers))
        self.metrics_table.setHorizontalHeaderLabels(headers)

        # Set up table data
        self.metrics_table.setRowCount(len(self.comparison_data))

        for row, data in enumerate(self.comparison_data):
            self.metrics_table.setItem(row, 0, QTableWidgetItem(data['name']))
            self.metrics_table.setItem(
                row, 1, QTableWidgetItem(str(data['total_commands'])))
            self.metrics_table.setItem(
                row, 2, QTableWidgetItem(f"{data['total_time']:.1f}s"))
            self.metrics_table.setItem(
                row, 3, QTableWidgetItem(f"{data['apm']:.1f}"))
            self.metrics_table.setItem(
                row, 4, QTableWidgetItem(f"{data['fitness']:.2f}"))
            self.metrics_table.setItem(row, 5, QTableWidgetItem(
                f"{data['resource_efficiency']:.1f}%"))

        # Auto-resize columns
        self.metrics_table.resizeColumnsToContents()

    def _update_timeline_comparison(self):
        """Update the timeline comparison chart."""
        self.timeline_ax.clear()

        if not self.comparison_data:
            self.timeline_ax.text(0.5, 0.5, 'No build orders to compare',
                                  transform=self.timeline_ax.transAxes,
                                  ha='center', va='center')
            self.timeline_canvas.draw()
            return

        # Plot each build order's timeline
        colors = plt.cm.Set3(np.linspace(0, 1, len(self.comparison_data)))

        for i, data in enumerate(self.comparison_data):
            if not data['commands']:
                continue

            # Plot command timeline
            times = [cmd.time for cmd in data['commands']]
            indices = list(range(len(times)))

            self.timeline_ax.scatter(times, indices,
                                     label=data['name'],
                                     color=colors[i],
                                     alpha=0.7,
                                     s=50)

        self.timeline_ax.set_title("Build Order Timeline Comparison")
        self.timeline_ax.set_xlabel("Time (seconds)")
        self.timeline_ax.set_ylabel("Command Order")
        self.timeline_ax.legend()
        self.timeline_ax.grid(True, alpha=0.3)

        self.timeline_canvas.draw()

    def _update_performance_comparison(self):
        """Update the performance comparison chart."""
        self.performance_ax.clear()

        if not self.comparison_data:
            self.performance_ax.text(0.5, 0.5, 'No build orders to compare',
                                     transform=self.performance_ax.transAxes,
                                     ha='center', va='center')
            self.performance_canvas.draw()
            return

        # Prepare data for bar chart
        names = [data['name'] for data in self.comparison_data]
        fitness_scores = [data['fitness'] for data in self.comparison_data]
        apm_scores = [data['apm'] for data in self.comparison_data]
        efficiency_scores = [data['resource_efficiency']
                             for data in self.comparison_data]

        # Create grouped bar chart
        x = np.arange(len(names))
        width = 0.25

        self.performance_ax.bar(x - width, fitness_scores,
                                width, label='Fitness', alpha=0.8)
        self.performance_ax.bar(x, apm_scores, width, label='APM', alpha=0.8)
        self.performance_ax.bar(
            x + width, efficiency_scores, width, label='Resource Efficiency', alpha=0.8)

        self.performance_ax.set_title("Performance Metrics Comparison")
        self.performance_ax.set_xlabel("Build Orders")
        self.performance_ax.set_ylabel("Score")
        self.performance_ax.set_xticks(x)
        self.performance_ax.set_xticklabels(names, rotation=45)
        self.performance_ax.legend()
        self.performance_ax.grid(True, alpha=0.3)

        self.performance_canvas.draw()

    def get_comparison_summary(self) -> str:
        """Get a text summary of the comparison."""
        if not self.comparison_data:
            return "No build orders to compare."

        summary = "Build Order Comparison Summary:\n\n"

        # Find best performers
        best_fitness = max(self.comparison_data, key=lambda x: x['fitness'])
        best_apm = max(self.comparison_data, key=lambda x: x['apm'])
        best_efficiency = max(self.comparison_data,
                              key=lambda x: x['resource_efficiency'])

        summary += f"Best Fitness: {best_fitness['name']} ({best_fitness['fitness']:.2f})\n"
        summary += f"Best APM: {best_apm['name']} ({best_apm['apm']:.1f})\n"
        summary += f"Best Resource Efficiency: {best_efficiency['name']} ({best_efficiency['resource_efficiency']:.1f}%)\n\n"

        # Detailed comparison
        summary += "Detailed Metrics:\n"
        for data in self.comparison_data:
            summary += f"\n{data['name']}:\n"
            summary += f"  Commands: {data['total_commands']}\n"
            summary += f"  Time: {data['total_time']:.1f}s\n"
            summary += f"  APM: {data['apm']:.1f}\n"
            summary += f"  Fitness: {data['fitness']:.2f}\n"
            summary += f"  Resource Efficiency: {data['resource_efficiency']:.1f}%\n"

        return summary


if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    w = BuildOrderComparisonWidget()
    w.show()
    sys.exit(app.exec())
