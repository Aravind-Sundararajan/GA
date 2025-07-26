"""
Results widget for SpearOfAdun application.
Handles optimization results display.
"""

from typing import Dict, Any, Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QTextEdit, QPushButton,
    QProgressBar, QLabel
)
from PySide6.QtCore import Qt

from ga_sc.ui.base_widget import BaseWidget


class ResultsWidget(BaseWidget):
    """Widget for displaying optimization results."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        # Remove the direct _setup_ui() call - let initialize() handle it

    def __repr__(self) -> str:
        return f"ResultsWidget(version={self._version}, race={self._race_name})"

    def _setup_ui(self) -> None:
        """
        Setup the optimization results UI.

        Creates three main sections:
        - Progress group: Progress label and progress bar
        - Control buttons: Start, stop, and save buttons
        - Results group: Text area for displaying optimization results
        """
        # Progress group
        progress_group = QGroupBox("Optimization Progress")
        progress_layout = QVBoxLayout(progress_group)

        self.progress_label = QLabel("Ready to start optimization")
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        progress_layout.addWidget(self.progress_label)
        progress_layout.addWidget(self.progress_bar)

        self.main_layout.addWidget(progress_group)

        # Control buttons
        control_layout = QHBoxLayout()
        self.start_btn = QPushButton("Start Optimization")
        self.stop_btn = QPushButton("Stop Optimization")
        self.stop_btn.setEnabled(False)
        self.save_btn = QPushButton("Save Results")
        self.save_btn.setEnabled(False)

        control_layout.addWidget(self.start_btn)
        control_layout.addWidget(self.stop_btn)
        control_layout.addWidget(self.save_btn)
        control_layout.addStretch()

        self.main_layout.addLayout(control_layout)

        # Results group
        results_group = QGroupBox("Optimization Results")
        results_layout = QVBoxLayout(results_group)

        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        self.results_text.setPlaceholderText(
            "Optimization results will appear here...")

        results_layout.addWidget(self.results_text)

        self.main_layout.addWidget(results_group)

    def set_progress(self, population: int, generation: int, best_fitness: float, total_generations: int = 1000):
        """
        Update the optimization progress display.

        Args:
            population (int): Current population number
            generation (int): Current generation number
            best_fitness (float): Best fitness value found so far
            total_generations (int): Total number of generations to run

        Updates the progress label with current information and
        calculates progress bar percentage based on generation completion.
        """
        if not self._is_initialized:
            return

        if self.progress_label:
            self.progress_label.setText(
                f"Population {population}, Generation {generation}, Best Fitness: {best_fitness:.4f}")

        if self.progress_bar:
            # Calculate progress as percentage of generations
            progress = min(100, int((generation / total_generations) * 100))
            self.progress_bar.setValue(progress)

    def set_results(self, results: Dict[str, Any]):
        """
        Display optimization results in the text area.

        Args:
            results (Dict[str, Any]): Optimization results dictionary containing:
                - best_fitness: Best fitness value achieved
                - generations: Number of generations completed
                - population_size: Population size used
                - execution_time: Time taken for optimization
                - best_build_order: Best build order found
                - statistics: Additional optimization statistics

        Formats the results into a readable text display and enables
        the save button for exporting results.
        """
        if not self._is_initialized or not self.results_text:
            return

        # Format results for display
        result_text = "Optimization Results:\n"
        result_text += "=" * 50 + "\n\n"

        # Add basic results
        if "best_fitness" in results:
            result_text += f"Best Fitness: {results['best_fitness']:.4f}\n"

        if "generations" in results:
            result_text += f"Generations Completed: {results['generations']}\n"

        if "population_size" in results:
            result_text += f"Population Size: {results['population_size']}\n"

        if "time_taken" in results:
            result_text += f"Execution Time: {results['time_taken']:.2f} seconds\n"

        if "race_type" in results:
            result_text += f"Race: {results['race_type']}\n"

        result_text += "\n"

        # Add build order if available
        if "best_build_order" in results and results["best_build_order"]:
            result_text += "Best Build Order Found:\n"
            result_text += "-" * 30 + "\n"

            build_order = results["best_build_order"]
            if isinstance(build_order, list):
                if len(build_order) == 0:
                    result_text += "No build order found (empty chromosome)\n"
                else:
                    for i, command in enumerate(build_order, 1):
                        result_text += f"{i:3d}. {command}\n"

                    # Add build order statistics
                    result_text += f"\nBuild Order Statistics:\n"
                    result_text += f"Total Commands: {len(build_order)}\n"

                    # Count command types
                    unit_count = sum(
                        1 for cmd in build_order if "Build " in cmd and "Build Building" not in cmd)
                    building_count = sum(
                        1 for cmd in build_order if "Build Building" in cmd)
                    upgrade_count = sum(
                        1 for cmd in build_order if "Research " in cmd)

                    result_text += f"Units: {unit_count}\n"
                    result_text += f"Buildings: {building_count}\n"
                    result_text += f"Upgrades: {upgrade_count}\n"

                    # Calculate estimated duration
                    if build_order:
                        try:
                            last_time = float(
                                build_order[-1].split("s")[0].strip())
                            result_text += f"Estimated Duration: {last_time:.1f} seconds\n"
                        except (ValueError, IndexError):
                            pass
            else:
                result_text += str(build_order)
        else:
            result_text += "No build order found in results.\n"

        result_text += "\n"

        # Add statistics if available
        if "statistics" in results:
            result_text += "Additional Statistics:\n"
            result_text += "-" * 30 + "\n"
            stats = results["statistics"]
            for key, value in stats.items():
                if isinstance(value, float):
                    result_text += f"{key}: {value:.4f}\n"
                else:
                    result_text += f"{key}: {value}\n"

        # Add target achievement information
        if "best_fitness" in results:
            fitness = results["best_fitness"]
            if fitness > 0.8:
                result_text += "\n🎯 Target Achievement: EXCELLENT\n"
            elif fitness > 0.6:
                result_text += "\n🎯 Target Achievement: GOOD\n"
            elif fitness > 0.4:
                result_text += "\n🎯 Target Achievement: FAIR\n"
            elif fitness > 0.2:
                result_text += "\n🎯 Target Achievement: POOR\n"
            else:
                result_text += "\n🎯 Target Achievement: FAILED\n"

        # Set the text
        self.results_text.setPlainText(result_text)

        # Enable save button
        if self.save_btn:
            self.save_btn.setEnabled(True)

    def clear_results(self):
        """
        Clear the optimization results display.

        Clears the results text area, resets the progress bar to 0,
        resets the progress label to "Ready to start optimization",
        and disables the save button.
        """
        if self.results_text:
            self.results_text.clear()
        if self.progress_bar:
            self.progress_bar.setValue(0)
        if self.progress_label:
            self.progress_label.setText("Ready to start optimization")
        if self.save_btn:
            self.save_btn.setEnabled(False)

    def set_optimization_running(self, running: bool):
        """
        Set the optimization running state.

        Args:
            running (bool): True if optimization is running, False if stopped

        Enables/disables the start and stop buttons based on the
        optimization state to prevent multiple simultaneous runs.
        """
        if not self._is_initialized:
            return

        if self.start_btn:
            self.start_btn.setEnabled(not running)
        if self.stop_btn:
            self.stop_btn.setEnabled(running)

    def get_data(self) -> Dict[str, Any]:
        """
        Get the results widget data.

        Returns:
            Dict[str, Any]: Dictionary containing:
                - results_text: Current text in the results area
                - progress: Current progress bar value
        """
        return {
            "results_text": self.results_text.toPlainText() if self.results_text else "",
            "progress": self.progress_bar.value() if self.progress_bar else 0
        }

    def set_data(self, data: Dict[str, Any]):
        """
        Set the results widget data.

        Args:
            data (Dict[str, Any]): Dictionary containing:
                - results_text: Text to display in the results area
                - progress: Progress bar value to set

        Updates the results text area and progress bar with the provided data.
        """
        if not self._is_initialized:
            return

        if self.results_text:
            self.results_text.setPlainText(data.get("results_text", ""))
        if self.progress_bar:
            self.progress_bar.setValue(data.get("progress", 0))

    def clear(self):
        """
        Clear all results data.

        Clears the results display by calling clear_results().
        """
        self.clear_results()


if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    w = ResultsWidget()
    w.show()
    sys.exit(app.exec())
