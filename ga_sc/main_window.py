"""
Main window class for SpearOfAdun Python port.
"""

import os
from typing import Optional, Dict, List
from PySide6.QtWidgets import (
    QMainWindow, QMdiArea,
    QVBoxLayout, QHBoxLayout, QWidget, QComboBox,
    QLabel, QFileDialog, QMessageBox,
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QKeySequence,  QAction

from .child_window import ChildWindow
from .SC2.version import SC2Version
from .SC2.race_info import SC2RaceInfo


class MainWindow(QMainWindow):
    """
    Main window class for SpearOfAdun.

    This corresponds to the C++ MyFrame class and provides the MDI parent window
    with menu bar, toolbar, and child window management.
    """

    def __init__(self):
        """Initialize the main window."""
        super().__init__()

        self.setWindowTitle("SpearOfAdun - StarCraft 2 Build Order Optimizer")
        self.setGeometry(100, 100, 1200, 800)

        # Initialize member variables
        self.mdi_area = None
        self.games_by_short_description: Dict[str, Dict[str, SC2Version]] = {}
        self.games_by_long_description: Dict[str, Dict[str, SC2Version]] = {}
        self.current_version: Optional[SC2Version] = None
        self.game_combo: Optional[QComboBox] = None
        self.version_combo: Optional[QComboBox] = None

        # Setup UI
        self._setup_ui()
        self._setup_menu_bar()
        self._setup_toolbar()
        self._setup_status_bar()
        self._load_versions()

        # Setup timer for periodic updates
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._on_timer)
        self.update_timer.start(1000)  # Update every second

    def _setup_ui(self):
        """Setup the main UI components."""
        # Create central widget with layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)

        # Create game/version selection bar
        selection_widget = QWidget()
        selection_layout = QHBoxLayout(selection_widget)

        # Game selection
        game_label = QLabel("Game:")
        self.game_combo = QComboBox()
        self.game_combo.currentTextChanged.connect(self._on_game_selected)

        # Version selection
        version_label = QLabel("Version:")
        self.version_combo = QComboBox()
        self.version_combo.currentTextChanged.connect(
            self._on_version_selected)

        selection_layout.addWidget(game_label)
        selection_layout.addWidget(self.game_combo)
        selection_layout.addWidget(version_label)
        selection_layout.addWidget(self.version_combo)
        selection_layout.addStretch()

        # Create MDI area
        self.mdi_area = QMdiArea()
        self.mdi_area.setViewMode(QMdiArea.TabbedView)
        self.mdi_area.setTabsClosable(True)
        self.mdi_area.setTabsMovable(True)

        layout.addWidget(selection_widget)
        layout.addWidget(self.mdi_area)

    def _setup_menu_bar(self):
        """Setup the menu bar."""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("&File")

        new_action = QAction("&New", self)
        new_action.setShortcut(QKeySequence.New)
        new_action.triggered.connect(self._on_new_window)
        file_menu.addAction(new_action)

        # Race submenu
        race_menu = file_menu.addMenu("New &Race")

        protoss_action = QAction("&Protoss", self)
        protoss_action.triggered.connect(lambda: self._on_new_race("Protoss"))
        race_menu.addAction(protoss_action)

        terran_action = QAction("&Terran", self)
        terran_action.triggered.connect(lambda: self._on_new_race("Terran"))
        race_menu.addAction(terran_action)

        zerg_action = QAction("&Zerg", self)
        zerg_action.triggered.connect(lambda: self._on_new_race("Zerg"))
        race_menu.addAction(zerg_action)

        file_menu.addSeparator()

        open_action = QAction("&Open...", self)
        open_action.setShortcut(QKeySequence.Open)
        open_action.triggered.connect(self._on_open)
        file_menu.addAction(open_action)

        save_action = QAction("&Save", self)
        save_action.setShortcut(QKeySequence.Save)
        save_action.triggered.connect(self._on_save)
        file_menu.addAction(save_action)

        save_as_action = QAction("Save &As...", self)
        save_as_action.setShortcut(QKeySequence.SaveAs)
        save_as_action.triggered.connect(self._on_save_as)
        file_menu.addAction(save_as_action)

        file_menu.addSeparator()

        close_all_action = QAction("Close &All", self)
        close_all_action.triggered.connect(self._on_close_all)
        file_menu.addAction(close_all_action)

        file_menu.addSeparator()

        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # View menu
        view_menu = menubar.addMenu("&View")

        fullscreen_action = QAction("&Full Screen", self)
        fullscreen_action.setShortcut(QKeySequence("F11"))
        fullscreen_action.triggered.connect(self._on_fullscreen)
        view_menu.addAction(fullscreen_action)

        # Help menu
        help_menu = menubar.addMenu("&Help")

        about_action = QAction("&About", self)
        about_action.triggered.connect(self._on_about)
        help_menu.addAction(about_action)

        check_updates_action = QAction("Check for &Updates", self)
        check_updates_action.triggered.connect(self._on_check_updates)
        help_menu.addAction(check_updates_action)

    def _setup_toolbar(self):
        """Setup the toolbar."""
        toolbar = self.addToolBar("Main Toolbar")
        toolbar.setMovable(False)

        # New action
        new_action = QAction("New", self)
        new_action.triggered.connect(self._on_new_window)
        toolbar.addAction(new_action)

        toolbar.addSeparator()

        # Open action
        open_action = QAction("Open", self)
        open_action.triggered.connect(self._on_open)
        toolbar.addAction(open_action)

        # Save action
        save_action = QAction("Save", self)
        save_action.triggered.connect(self._on_save)
        toolbar.addAction(save_action)

    def _setup_status_bar(self):
        """Setup the status bar."""
        self.statusBar().showMessage("Ready")

    def _load_versions(self):
        """Load available SC2 versions."""
        try:
            # This would load from SC2 version files
            # For now, we'll create some dummy versions
            versions = {
                "StarCraft II": {
                    "Wings of Liberty": SC2Version("Wings of Liberty", "1.0"),
                    "Heart of the Swarm": SC2Version("Heart of the Swarm", "2.0"),
                    "Legacy of the Void": SC2Version("Legacy of the Void", "3.0"),
                }
            }

            self.games_by_short_description = versions
            self.games_by_long_description = versions

            # Populate combo boxes
            self.game_combo.addItems(versions.keys())
            if versions:
                self._on_game_selected(list(versions.keys())[0])

        except Exception as e:
            print(f"Failed to load versions: {e}")

    def _on_game_selected(self, game_name: str):
        """Handle game selection."""
        if game_name in self.games_by_short_description:
            versions = self.games_by_short_description[game_name]

            self.version_combo.clear()
            self.version_combo.addItems(versions.keys())

            if versions:
                self._on_version_selected(list(versions.keys())[0])

    def _on_version_selected(self, version_name: str):
        """Handle version selection."""
        game_name = self.game_combo.currentText()
        if game_name in self.games_by_short_description:
            versions = self.games_by_short_description[game_name]
            if version_name in versions:
                self.current_version = versions[version_name]
                self.statusBar().showMessage(
                    f"Selected: {game_name} - {version_name}")

                # Update all existing child windows with the new version
                self._update_child_windows_version()

    def _update_child_windows_version(self):
        """Update all child windows with the current version."""
        if not self.current_version:
            return

        for sub_window in self.mdi_area.subWindowList():
            child = sub_window.widget()
            if hasattr(child, 'update_version'):
                child.update_version(self.current_version)

    def _on_new_window(self):
        """Create a new child window."""
        if self.current_version:
            child = ChildWindow(self.mdi_area, self.current_version)
            sub_window = self.mdi_area.addSubWindow(child)
            sub_window.setWindowTitle(
                f"New Build Order - {self.current_version.name}")
            sub_window.show()
        else:
            QMessageBox.warning(self, "No Version Selected",
                                "Please select a game version first.")

    def _on_new_race(self, race_name: str):
        """Create a new child window for a specific race."""
        if self.current_version:
            child = ChildWindow(self.mdi_area, self.current_version, race_name)
            sub_window = self.mdi_area.addSubWindow(child)
            sub_window.setWindowTitle(
                f"New {race_name} Build Order - {self.current_version.name}")
            sub_window.show()
        else:
            QMessageBox.warning(self, "No Version Selected",
                                "Please select a game version first.")

    def _on_open(self):
        """
        Open a build order file.

        Opens a file dialog to select an XML build order file,
        creates a new child window, and loads the build order data.
        """
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open Build Order", "",
            "SpearOfAdun Files (*.xml);;All Files (*)"
        )
        if file_path:
            try:
                # Create a new child window with a default version (will be updated by XML)
                if self.current_version:
                    child = ChildWindow(self.mdi_area, self.current_version)
                    sub_window = self.mdi_area.addSubWindow(child)

                    # Load the file data into the child window
                    child._load_from_file(file_path)

                    # Update main window version selection to match loaded XML
                    if hasattr(child, 'version') and child.version:
                        # Update the version combo box to match the loaded version
                        if self.version_combo and child.version.name in [self.version_combo.itemText(i) for i in range(self.version_combo.count())]:
                            self.version_combo.setCurrentText(
                                child.version.name)
                            # Update current_version to match
                            self.current_version = child.version

                    # Set window title based on loaded data
                    race_name = child.race_name or "Unknown"
                    sub_window.setWindowTitle(
                        f"{race_name} Build Order - {child.version.name if hasattr(child, 'version') and child.version else self.current_version.name}")
                    sub_window.show()
                else:
                    QMessageBox.warning(self, "No Version Selected",
                                        "Please select a game version first.")
            except Exception as e:
                QMessageBox.critical(self, "Open Error",
                                     f"Failed to open file: {e}")

    def _on_save(self):
        """Save the current build order."""
        active_window = self.mdi_area.activeSubWindow()
        if active_window:
            child = active_window.widget()
            if hasattr(child, 'do_save'):
                child.do_save()
        else:
            QMessageBox.warning(self, "No Active Window",
                                "No build order window is active.")

    def _on_save_as(self):
        """Save the current build order with a new name."""
        active_window = self.mdi_area.activeSubWindow()
        if active_window:
            child = active_window.widget()
            if hasattr(child, 'do_save_as'):
                child.do_save_as()
        else:
            QMessageBox.warning(self, "No Active Window",
                                "No build order window is active.")

    def _on_close_all(self):
        """Close all child windows."""
        self.mdi_area.closeAllSubWindows()

    def _on_fullscreen(self):
        """Toggle fullscreen mode."""
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def _on_about(self):
        """Show about dialog."""
        QMessageBox.about(self, "About Spear of Adun",
                          "Spear of Adun - StarCraft 2 Build Order Optimizer\n\n"
                          "A Python port of SpearOfAdun using PySide6 and genetic algorithms.\n\n"
                          "Version 0.1.0")

    def _on_check_updates(self):
        """Check for updates."""
        QMessageBox.information(self, "Check for Updates",
                                "Update checking not implemented yet.")

    def _on_timer(self):
        """Handle periodic timer updates."""
        # Update status bar with active window count
        active_count = len(self.mdi_area.subWindowList())
        self.statusBar().showMessage(f"Ready - {active_count} windows open")

    def closeEvent(self, event):
        """Handle window close event."""
        # Close all child windows
        self.mdi_area.closeAllSubWindows()

        # Stop timer
        self.update_timer.stop()

        # Accept the close event
        event.accept()
