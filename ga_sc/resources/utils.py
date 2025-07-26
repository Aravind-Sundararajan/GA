"""
Resource utilities for easy access to application images and icons.
"""

from typing import Optional
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtCore import QSize

from . import resources_rc


class ResourceManager:
    """
    Manager class for accessing application resources.

    Provides easy access to images, icons, and other resources
    compiled from the Qt resource system.
    """

    @staticmethod
    def get_race_icon(race: str, size: Optional[QSize] = None) -> QIcon:
        """
        Get a race-specific icon.

        Args:
            race: Race name ('protoss', 'terran', 'zerg')
            size: Optional size for the icon

        Returns:
            QIcon for the specified race
        """
        race = race.lower()

        if race == 'protoss':
            icon_path = ":/images/Protoss.png"
        elif race == 'terran':
            icon_path = ":/images/Terran.png"
        elif race == 'zerg':
            icon_path = ":/images/Zerg.png"
        else:
            # Default to protoss if unknown race
            icon_path = ":/images/Protoss.png"

        icon = QIcon(icon_path)
        if size:
            icon = QIcon(icon.pixmap(size))

        return icon

    @staticmethod
    def get_race_small_icon(race: str) -> QIcon:
        """
        Get a small race-specific icon (16x16).

        Args:
            race: Race name ('protoss', 'terran', 'zerg')

        Returns:
            QIcon for the specified race
        """
        race = race.lower()

        if race == 'protoss':
            icon_path = ":/images/sc2_icon_protoss_16.png"
        elif race == 'terran':
            icon_path = ":/images/sc2_icon_terran_16.png"
        elif race == 'zerg':
            icon_path = ":/images/sc2_icon_zerg_16.png"
        else:
            # Default to protoss if unknown race
            icon_path = ":/images/sc2_icon_protoss_16.png"

        return QIcon(icon_path)

    @staticmethod
    def get_app_icon(size: str = "normal") -> QIcon:
        """
        Get the application icon.

        Args:
            size: Icon size ('small', 'normal', 'large', 'f16', 'f32', 'f64')

        Returns:
            QIcon for the application
        """
        if size == "small":
            icon_path = ":/images/SC2FusionSmall.png"
        elif size == "f16":
            icon_path = ":/images/SC2FusionF16.png"
        elif size == "f32":
            icon_path = ":/images/SC2FusionF32.png"
        elif size == "f64":
            icon_path = ":/images/SC2FusionF64.png"
        else:  # normal
            icon_path = ":/images/SC2Fusion.png"

        return QIcon(icon_path)

    @staticmethod
    def get_action_icon(action: str) -> QIcon:
        """
        Get an action icon (file operations, etc.).

        Args:
            action: Action name ('new', 'open', 'save', 'copy', 'cut', 'paste', 'print', 'help')

        Returns:
            QIcon for the specified action
        """
        action_map = {
            'new': ':/images/new.xpm',
            'open': ':/images/open.xpm',
            'save': ':/images/save.xpm',
            'copy': ':/images/copy.xpm',
            'cut': ':/images/cut.xpm',
            'paste': ':/images/paste.xpm',
            'print': ':/images/print.xpm',
            'help': ':/images/help.xpm',
            'preview': ':/images/preview.xpm',
            'gantt': ':/images/gantt.xpm'
        }

        icon_path = action_map.get(action.lower(), ':/images/help.xpm')
        return QIcon(icon_path)

    @staticmethod
    def get_pixmap(resource_path: str) -> QPixmap:
        """
        Get a pixmap from a resource path.

        Args:
            resource_path: Resource path (e.g., ":/images/Protoss.png")

        Returns:
            QPixmap from the resource
        """
        return QPixmap(resource_path)

    @staticmethod
    def get_icon(resource_path: str) -> QIcon:
        """
        Get an icon from a resource path.

        Args:
            resource_path: Resource path (e.g., ":/images/Protoss.png")

        Returns:
            QIcon from the resource
        """
        return QIcon(resource_path)


# Convenience functions
def get_race_icon(race: str, size: Optional[QSize] = None) -> QIcon:
    """Get a race-specific icon."""
    return ResourceManager.get_race_icon(race, size)


def get_race_small_icon(race: str) -> QIcon:
    """Get a small race-specific icon."""
    return ResourceManager.get_race_small_icon(race)


def get_app_icon(size: str = "normal") -> QIcon:
    """Get the application icon."""
    return ResourceManager.get_app_icon(size)


def get_action_icon(action: str) -> QIcon:
    """Get an action icon."""
    return ResourceManager.get_action_icon(action)


def get_pixmap(resource_path: str) -> QPixmap:
    """Get a pixmap from a resource path."""
    return ResourceManager.get_pixmap(resource_path)


def get_icon(resource_path: str) -> QIcon:
    """Get an icon from a resource path."""
    return ResourceManager.get_icon(resource_path)
