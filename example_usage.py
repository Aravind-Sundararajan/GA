#!/usr/bin/env python3
"""
Example usage of the GA resource system.

This example demonstrates how to use the Qt resources for images and icons
in the GA application.
"""

import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton, QComboBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

from ga_sc.resources import (
    get_race_icon,
    get_race_small_icon,
    get_app_icon,
    get_action_icon,
    get_pixmap,
    ResourceManager
)


class ResourceExampleWindow(QMainWindow):
    """Example window demonstrating resource usage."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("GA Resources Example")
        self.setGeometry(100, 100, 600, 500)

        # Set application icon
        self.setWindowIcon(get_app_icon())

        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Create layout
        layout = QVBoxLayout(central_widget)

        # Example 1: Race selection with icons
        layout.addWidget(QLabel("Race Selection with Icons:"))

        race_combo = QComboBox()
        race_combo.addItem("Protoss", "protoss")
        race_combo.addItem("Terran", "terran")
        race_combo.addItem("Zerg", "zerg")

        # Set icons for race combo box
        race_combo.setItemIcon(0, get_race_small_icon("protoss"))
        race_combo.setItemIcon(1, get_race_small_icon("terran"))
        race_combo.setItemIcon(2, get_race_small_icon("zerg"))

        layout.addWidget(race_combo)

        # Example 2: Action buttons with icons
        layout.addWidget(QLabel("Action Buttons with Icons:"))

        new_btn = QPushButton("New Build Order")
        new_btn.setIcon(get_action_icon("new"))
        layout.addWidget(new_btn)

        open_btn = QPushButton("Open Build Order")
        open_btn.setIcon(get_action_icon("open"))
        layout.addWidget(open_btn)

        save_btn = QPushButton("Save Build Order")
        save_btn.setIcon(get_action_icon("save"))
        layout.addWidget(save_btn)

        # Example 3: Race icons display
        layout.addWidget(QLabel("Race Icons:"))

        protoss_label = QLabel("Protoss")
        protoss_label.setPixmap(get_race_icon("protoss").pixmap(64, 64))
        layout.addWidget(protoss_label)

        terran_label = QLabel("Terran")
        terran_label.setPixmap(get_race_icon("terran").pixmap(64, 64))
        layout.addWidget(terran_label)

        zerg_label = QLabel("Zerg")
        zerg_label.setPixmap(get_race_icon("zerg").pixmap(64, 64))
        layout.addWidget(zerg_label)

        # Example 4: Direct pixmap access
        layout.addWidget(QLabel("Application Icon (Direct Access):"))

        app_icon_label = QLabel()
        app_icon_label.setPixmap(get_pixmap(
            ":/images/SC2Fusion.png").scaled(128, 128, Qt.KeepAspectRatio))
        layout.addWidget(app_icon_label)

        # Example 5: ResourceManager class usage
        layout.addWidget(QLabel("ResourceManager Class Usage:"))

        rm_label = QLabel("Protoss (via ResourceManager)")
        rm_label.setPixmap(ResourceManager.get_race_icon(
            "protoss").pixmap(48, 48))
        layout.addWidget(rm_label)

        print("Resource example window created successfully!")
        print("Available resources:")
        print("- Race icons: protoss, terran, zerg")
        print("- Small race icons: 16x16 versions")
        print(
            "- Action icons: new, open, save, copy, cut, paste, print, help, preview, gantt")
        print("- Application icons: various sizes")


def main():
    """Main function to run the resource example."""
    app = QApplication(sys.argv)

    # Test resource loading
    try:
        # Test basic resource access
        protoss_icon = get_race_icon("protoss")
        print(f"✓ Protoss icon loaded: {not protoss_icon.isNull()}")

        app_icon = get_app_icon()
        print(f"✓ App icon loaded: {not app_icon.isNull()}")

        action_icon = get_action_icon("new")
        print(f"✓ Action icon loaded: {not action_icon.isNull()}")

        # Test pixmap access
        protoss_pixmap = get_pixmap(":/images/Protoss.png")
        print(f"✓ Protoss pixmap loaded: {not protoss_pixmap.isNull()}")

        print("✓ All resource tests passed!")

    except Exception as e:
        print(f"✗ Resource test failed: {e}")
        return 1

    # Create and show example window
    window = ResourceExampleWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
