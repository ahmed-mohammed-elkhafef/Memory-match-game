"""Re-export the shared screen pieces so existing imports keep working.

The classes now live in their own modules: :mod:`screens.base` holds
``BaseScreen``, :mod:`screens.widgets` holds the drawn widgets, and the number
formatting moved to :mod:`memory_match.interfaces.formatting`. This module holds
no logic; it only repeats the names for code that imports them from the package.
"""

from __future__ import annotations

from memory_match.interfaces.screens.base import BaseScreen
from memory_match.interfaces.screens.widgets import (
    CanvasButton,
    CanvasSlider,
    CanvasToggle,
    ScrollList,
    clamp,
)

__all__ = [
    "BaseScreen",
    "CanvasButton",
    "CanvasSlider",
    "CanvasToggle",
    "ScrollList",
    "clamp",
]
