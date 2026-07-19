"""
SC2Version class for managing StarCraft 2 version information.
"""

from typing import Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class SC2Version:
    """
    Represents a StarCraft 2 version with its associated data.

    This corresponds to the C++ SC2Version class.
    """

    name: str
    version_string: str
    description: Optional[str] = None
    data_path: Optional[str] = None

    def __post_init__(self):
        """Initialize the version after creation."""
        if self.description is None:
            self.description = f"StarCraft II {self.name}"

        if self.data_path is None:
            # Default data path structure
            self.data_path = f"data/{self.name.lower().replace(' ', '_')}"

    def get_name(self) -> str:
        """Get the version name."""
        return self.name

    def get_version_string(self) -> str:
        """Get the version string."""
        return self.version_string

    def get_description(self) -> str:
        """Get the version description."""
        return self.description

    def get_data_path(self) -> str:
        """Get the data path for this version."""
        return self.data_path

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "name": self.name,
            "version_string": self.version_string,
            "description": self.description,
            "data_path": self.data_path
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SC2Version':
        """Create from dictionary."""
        return cls(
            name=data["name"],
            version_string=data["version_string"],
            description=data.get("description"),
            data_path=data.get("data_path")
        )

    def __str__(self) -> str:
        """String representation."""
        return f"{self.name} ({self.version_string})"

    def __repr__(self) -> str:
        """Detailed string representation."""
        return f"SC2Version(name='{self.name}', version_string='{self.version_string}')"
