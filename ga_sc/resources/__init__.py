"""
Resources package for GA application.

This package contains image resources and compiled Qt resources.
"""

# Import the compiled resources when available
try:
    from . import resources_rc
except ImportError:
    # Resources not compiled yet, this is normal during development
    pass

# Import utility functions
from .utils import (
    ResourceManager,
    get_race_icon,
    get_race_small_icon,
    get_app_icon,
    get_action_icon,
    get_pixmap,
    get_icon
)

__all__ = [
    'resources_rc',
    'ResourceManager',
    'get_race_icon',
    'get_race_small_icon',
    'get_app_icon',
    'get_action_icon',
    'get_pixmap',
    'get_icon'
]
