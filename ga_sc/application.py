"""
Main application class for Spear of Adun.
"""

import sys
import os
from typing import Optional
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon

from .main_window import MainWindow


class SpearOfAdunApp(QApplication):
    """
    Main application class for Spear of Adun.

    This corresponds to the C++ MyApp class and handles application initialization,
    main window creation, and cleanup.
    """

    def __init__(self, argv: Optional[list] = None):
        """Initialize the application."""
        if argv is None:
            argv = sys.argv

        super().__init__(argv)

        # Set application properties
        self.setApplicationName("SpearOfAdun")
        self.setApplicationVersion("0.1.0")
        self.setOrganizationName("AspectWaltz")
        self.setOrganizationDomain("aravindsundararajan.tech")

        # Set application icon if available
        icon_path = os.path.join(os.path.dirname(
            __file__), "..", "..", "SCFusion", "Installer", "sf.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # Initialize application
        if not self._initialize():
            sys.exit(1)

    def _initialize(self) -> bool:
        """Initialize the application components."""
        try:
            # Set process priority (equivalent to BELOW_NORMAL_PRIORITY_CLASS)
            # Note: This is platform-specific and may not work on all systems
            if not self.isDebugMode():
                self._set_process_priority()

            # Create and show main window
            self.main_window = MainWindow()
            self.main_window.show()

            # Set as active window (using the non-deprecated method)
            self.main_window.activateWindow()

            return True

        except Exception as e:
            print(f"Failed to initialize application: {e}")
            return False

    def _set_process_priority(self):
        """Set process priority to below normal."""
        try:
            if sys.platform == "win32":
                import psutil
                process = psutil.Process()
                process.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
        except ImportError:
            # psutil not available, skip priority setting
            pass
        except Exception:
            # Priority setting failed, continue silently
            pass

    def isDebugMode(self) -> bool:
        """Check if running in debug mode."""
        return "--debug" in sys.argv or os.environ.get("SpearOfAdun_DEBUG") == "1"

    def run(self) -> int:
        """Run the application event loop."""
        return self.exec()

    def cleanup(self):
        """Clean up application resources."""
        try:
            # Cleanup code here if needed
            pass
        except Exception as e:
            print(f"Error during cleanup: {e}")


def main():
    """Main entry point for the application."""
    app = SpearOfAdunApp()
    return app.run()


if __name__ == "__main__":
    sys.exit(main())
