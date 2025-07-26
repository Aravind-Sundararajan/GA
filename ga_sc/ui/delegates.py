"""
Custom delegates for table widgets in SpearOfAdun application.
"""

from typing import List, Optional, Any, Union

# Try to import PySide6 components, but don't fail if not available
try:
    from PySide6.QtWidgets import (
        QStyledItemDelegate, QWidget, QComboBox, QSpinBox, QHBoxLayout
    )
    from PySide6.QtCore import Qt, QModelIndex, QPersistentModelIndex, QAbstractItemModel
    from PySide6.QtGui import QStandardItemModel
    PYSIDE6_AVAILABLE = True
except ImportError:
    # Create mock classes for when PySide6 is not available
    class QStyledItemDelegate:
        def __init__(self):
            pass

    class QWidget:
        def __init__(self, parent=None):
            pass

    class QComboBox:
        def __init__(self, parent=None):
            self.items = []

        def addItems(self, items):
            self.items = items

        def currentText(self):
            return ""

        def setCurrentText(self, text):
            pass

    class QSpinBox:
        def __init__(self, parent=None):
            pass

        def setRange(self, min_val, max_val):
            pass

        def setValue(self, value):
            pass

    class QHBoxLayout:
        def __init__(self, parent=None):
            pass

        def setContentsMargins(self, left, top, right, bottom):
            pass

        def addWidget(self, widget):
            pass

    class QModelIndex:
        pass

    class QPersistentModelIndex:
        pass

    class QAbstractItemModel:
        pass

    class QStandardItemModel:
        pass

    class Qt:
        class ItemDataRole:
            EditRole = 0

    PYSIDE6_AVAILABLE = False

# Import data from SCFusion XML files
from ..data import get_unit_list, get_building_list, get_research_list


class MultiUnitBuildingDelegate(QStyledItemDelegate):
    """Enhanced delegate for multiple unit/building selection with counts in waypoints."""

    def __init__(self, version_name: str, race_name: str, is_unit_column: bool = True):
        super().__init__()
        self.version_name: str = version_name
        self.race_name: str = race_name
        self.is_unit_column: bool = is_unit_column

        # Cache the available items for autocomplete
        try:
            if self.is_unit_column:
                self.available_items = get_unit_list(self.race_name)
            else:
                self.available_items = get_building_list(self.race_name)
        except Exception as e:
            print(
                f"Warning: Failed to load {'units' if self.is_unit_column else 'buildings'} for {self.race_name}: {e}")
            self.available_items = []

    def createEditor(self, parent: QWidget, option: Any, index: Union[QModelIndex, QPersistentModelIndex]) -> QWidget:
        """Create a text editor with autocomplete for multiple units/buildings."""
        try:
            from PySide6.QtWidgets import QLineEdit, QCompleter
            from PySide6.QtCore import QStringListModel

            # Create a line edit for text input
            editor = QLineEdit(parent)

            # Create autocompleter with available items
            if self.available_items:
                completer = QCompleter(self.available_items, editor)
                completer.setCaseSensitivity(Qt.CaseInsensitive)
                completer.setCompletionMode(QCompleter.PopupCompletion)
                editor.setCompleter(completer)

            # Set placeholder text to show expected format
            if self.is_unit_column:
                editor.setPlaceholderText(
                    "e.g., Zealot:2, Stalker:1 or Zealot, Stalker")
            else:
                editor.setPlaceholderText(
                    "e.g., Gateway:1, Pylon:2 or Gateway, Pylon")

            return editor

        except Exception as e:
            print(f"Warning: Failed to create multi-unit/building editor: {e}")
            # Fallback to simple line edit
            try:
                from PySide6.QtWidgets import QLineEdit
                editor = QLineEdit(parent)
                editor.setPlaceholderText("Enter units/buildings with counts")
                return editor
            except:
                return None

    def setEditorData(self, editor: QWidget, index: Union[QModelIndex, QPersistentModelIndex]) -> None:
        """Set the current value in the editor."""
        try:
            if hasattr(editor, 'setText'):
                current_value = index.data(Qt.EditRole)
                if current_value:
                    editor.setText(str(current_value))
        except Exception as e:
            print(f"Warning: Failed to set editor data: {e}")

    def setModelData(self, editor: QWidget, model: QAbstractItemModel, index: Union[QModelIndex, QPersistentModelIndex]) -> None:
        """Set the model data from the editor."""
        try:
            if hasattr(editor, 'text'):
                text = editor.text().strip()
                if text:
                    # Validate the input format
                    if self._validate_input(text):
                        model.setData(index, text, Qt.EditRole)
                    else:
                        # If invalid, try to format it as a simple list
                        formatted = self._format_simple_input(text)
                        if formatted:
                            model.setData(index, formatted, Qt.EditRole)
        except Exception as e:
            print(f"Warning: Failed to set model data: {e}")

    def _validate_input(self, text: str) -> bool:
        """Validate that the input follows the expected format."""
        if not text.strip():
            return True

        items = [item.strip() for item in text.split(',')]
        for item in items:
            if ':' in item:
                # Format: "Name:Count"
                parts = item.split(':', 1)
                if len(parts) != 2:
                    return False
                name = parts[0].strip()
                count_str = parts[1].strip()
                if not name or not count_str:
                    return False
                try:
                    count = int(count_str)
                    if count <= 0:
                        return False
                except ValueError:
                    return False
            else:
                # Format: "Name" (count defaults to 1)
                name = item.strip()
                if not name:
                    return False

        return True

    def _format_simple_input(self, text: str) -> str:
        """Format simple input (just names) into the expected format."""
        if not text.strip():
            return ""

        items = [item.strip() for item in text.split(',')]
        formatted_items = []

        for item in items:
            if item and ':' not in item:
                # Add count of 1 for simple names
                formatted_items.append(f"{item}:1")
            elif item and ':' in item:
                # Already formatted, keep as is
                formatted_items.append(item)

        return ", ".join(formatted_items)


class UnitBuildingDelegate(QStyledItemDelegate):
    """Delegate for unit/building selection in target tab."""

    def __init__(self, version_name: str, race_name: str, is_unit_column: bool = True):
        super().__init__()
        self.version_name: str = version_name
        self.race_name: str = race_name
        self.is_unit_column: bool = is_unit_column

    def __repr__(self) -> str:
        return f"UnitBuildingDelegate(version={self.version_name}, race={self.race_name}, is_unit_column={self.is_unit_column})"

    def createEditor(self, parent: QWidget, option: Any, index: Union[QModelIndex, QPersistentModelIndex]) -> QComboBox:
        """Create a combo box editor for unit/building selection."""
        combo = QComboBox(parent)

        try:
            if self.is_unit_column:
                items = get_unit_list(self.race_name)
            else:
                items = get_building_list(self.race_name)

            # Ensure items is a list and not None
            if items is None:
                items = []
            combo.addItems(items)
        except Exception as e:
            print(f"Warning: Failed to populate combo box: {e}")
            combo.addItems([])  # Add empty list as fallback

        return combo

    def setEditorData(self, editor: QWidget, index: Union[QModelIndex, QPersistentModelIndex]) -> None:
        """Set the current value in the editor."""
        value = index.data()
        if value and isinstance(editor, QComboBox):
            editor.setCurrentText(str(value))

    def setModelData(self, editor: QWidget, model: QAbstractItemModel, index: Union[QModelIndex, QPersistentModelIndex]) -> None:
        """Set the model data from the editor."""
        if isinstance(editor, QComboBox):
            model.setData(index, editor.currentText(),
                          Qt.ItemDataRole.EditRole)

    def paint(self, painter: Any, option: Any, index: Union[QModelIndex, QPersistentModelIndex]) -> None:
        """Paint the delegate cell content."""
        try:
            # Get the data to display
            value = index.data()
            if value:
                # Use the default painting behavior for text
                super().paint(painter, option, index)
            else:
                # Paint empty cell
                super().paint(painter, option, index)
        except Exception as e:
            print(f"Warning: Failed to paint delegate cell: {e}")
            # Fallback to default painting
            try:
                super().paint(painter, option, index)
            except Exception as fallback_error:
                print(
                    f"Warning: Fallback painting also failed: {fallback_error}")
                # Last resort - just paint the background
                try:
                    painter.fillRect(option.rect, option.palette.base())
                except Exception:
                    pass  # Give up if even background painting fails


class WaypointUnitsBuildingsDelegate(QStyledItemDelegate):
    """Delegate for waypoint units/buildings with count selection."""

    def __init__(self, version_name: str, race_name: str, is_unit_column: bool = True):
        super().__init__()
        self.version_name: str = version_name
        self.race_name: str = race_name
        self.is_unit_column: bool = is_unit_column

    def createEditor(self, parent: QWidget, option: Any, index: Union[QModelIndex, QPersistentModelIndex]) -> QComboBox:
        """Create a combo box editor for unit/building selection."""
        combo = QComboBox(parent)

        try:
            if self.is_unit_column:
                items = get_unit_list(self.race_name)
            else:
                items = get_building_list(self.race_name)

            # Ensure items is a list and not None
            if items is None:
                items = []
            combo.addItems(items)
        except Exception as e:
            print(f"Warning: Failed to populate combo box: {e}")
            combo.addItems([])  # Add empty list as fallback

        return combo

    def setEditorData(self, editor: QWidget, index: Union[QModelIndex, QPersistentModelIndex]) -> None:
        """Set the current value in the editor."""
        value = index.data()
        if value and isinstance(editor, QComboBox):
            editor.setCurrentText(str(value))

    def setModelData(self, editor: QWidget, model: QAbstractItemModel, index: Union[QModelIndex, QPersistentModelIndex]) -> None:
        """Set the model data from the editor."""
        if isinstance(editor, QComboBox):
            model.setData(index, editor.currentText(),
                          Qt.ItemDataRole.EditRole)
