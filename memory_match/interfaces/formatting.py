"""Format values for the screens.

Display helpers that need neither Tk nor a screen: a duration becomes MM:SS for
the gameplay header, the results screen and the leaderboard. They sit outside
``screens`` because they are about the numbers the interface shows, not about
how a screen is drawn, and this way a test can call them without a display.
"""

from __future__ import annotations


def format_duration(total_seconds: int) -> str:
    """Return whole seconds as MM:SS, never negative."""
    try:
        seconds = int(total_seconds)
    except (TypeError, ValueError):
        seconds = 0
    seconds = max(0, seconds)
    return f"{seconds // 60:02d}:{seconds % 60:02d}"
