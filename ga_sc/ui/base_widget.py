"""
Base widget class for all SpearOfAdun widgets.
Provides common functionality and interfaces.
"""

from typing import Optional, Dict, Any

# Try to import PySide6 components, but don't fail if not available
try:
    from PySide6.QtWidgets import QWidget, QVBoxLayout
    from PySide6.QtCore import Signal
    PYSIDE6_AVAILABLE = True
except ImportError:
    # Create mock classes for when PySide6 is not available
    class QWidget:
        def __init__(self, parent=None):
            pass

    class QVBoxLayout:
        def __init__(self, parent=None):
            pass

    class Signal:
        def __init__(self, *args):
            pass

        def emit(self, *args):
            pass

    PYSIDE6_AVAILABLE = False

from ga_sc.sc2.version import SC2Version
from ga_sc.sc2.race_types import RaceType


class BaseWidget(QWidget):
    """Base class for all widgets in the SpearOfAdun application."""

    # Common signals that widgets might emit
    data_changed = Signal()  # Emitted when widget data changes
    validation_changed = Signal(bool)  # Emitted when validation state changes

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._version: Optional[SC2Version] = None
        self._race_name: Optional[str] = None
        self._is_initialized = False

        # Create the main layout that all widgets use
        self._main_layout = QVBoxLayout(self)

    def __repr__(self):
        return f"BaseWidget(version={self._version}, race={self._race_name})"

    @property
    def main_layout(self) -> QVBoxLayout:
        """Get the main vertical layout for this widget."""
        return self._main_layout

    def set_version(self, version: SC2Version):
        """Set the SC2 version for this widget."""
        self._version = version
        self._on_version_changed()

    def set_race(self, race_name: str):
        """Set the race for this widget."""
        self._race_name = race_name
        self._on_race_changed()

    def get_version(self) -> Optional[SC2Version]:
        """Get the current SC2 version."""
        return self._version

    def get_race(self) -> Optional[str]:
        """Get the current race name."""
        return self._race_name

    def initialize(self) -> None:
        """Initialize the widget. Should be called after setup_ui()."""
        if not self._is_initialized:
            self._setup_ui()
            self._is_initialized = True

    def _setup_ui(self) -> None:
        """Setup the widget UI. Override in subclasses."""
        pass

    def _on_version_changed(self) -> None:
        """Handle version changes. Override in subclasses."""
        pass

    def _on_race_changed(self) -> None:
        """Handle race changes. Override in subclasses."""
        pass

    def get_data(self) -> Dict[str, Any]:
        """Get the widget's data. Override in subclasses."""
        return {}

    def set_data(self, data: Dict[str, Any]) -> None:
        """Set the widget's data. Override in subclasses."""
        pass

    def validate(self) -> bool:
        """Validate the widget's data. Override in subclasses."""
        return True

    def clear(self) -> None:
        """Clear the widget's data. Override in subclasses."""
        pass


if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    w = BaseWidget()
    w.show()
    sys.exit(app.exec())
