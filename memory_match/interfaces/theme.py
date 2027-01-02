"""Hold every colour, font, spacing and timing value used by the interface.

Nothing here imports Tk at module level beyond the font helper, so the module
can be imported without a display.
"""

from __future__ import annotations

import ctypes
import subprocess
import sys
import tkinter
import tkinter.font as tkinter_font
from dataclasses import dataclass
from pathlib import Path


ASSETS_DIRECTORY = Path(__file__).resolve().parent.parent.parent / "assets"
FONTS_DIRECTORY = ASSETS_DIRECTORY / "fonts"
HEADING_FONT_FILE = FONTS_DIRECTORY / "Fredoka.ttf"
BODY_FONT_FILE = FONTS_DIRECTORY / "NunitoSans.ttf"

HEADING_FAMILY = "Fredoka"
BODY_FAMILY = "Nunito Sans"

# First available family wins. The last entry is what Tk always provides.
HEADING_FALLBACKS = (
    HEADING_FAMILY,
    "Trebuchet MS",
    "Segoe UI",
    "Verdana",
    "DejaVu Sans",
    "TkDefaultFont",
)
BODY_FALLBACKS = (
    BODY_FAMILY,
    "Segoe UI",
    "Calibri",
    "Verdana",
    "DejaVu Sans",
    "TkDefaultFont",
)


class Palette:
    """Name the colours once so every screen draws from the same set."""

    # Deep navy base, taken from the darker parts of the Monsters Inc artwork.
    INK = "#0A1826"
    INK_SOFT = "#122A3F"
    PANEL = "#102438"
    PANEL_LIGHT = "#17334B"
    PANEL_BORDER = "#28516F"
    SHADOW = "#040D15"

    # Sulley teal, Mike yellow-green, Boo pink, Randall purple.
    PRIMARY = "#2FC4B2"
    PRIMARY_HOVER = "#4BD8C6"
    PRIMARY_PRESSED = "#1E9C8D"
    PRIMARY_TEXT = "#06202A"

    ACCENT = "#FFC24B"
    ACCENT_HOVER = "#FFD479"
    ACCENT_PRESSED = "#E0A429"
    ACCENT_TEXT = "#2B1B00"

    SECONDARY = "#8B6FD1"
    SECONDARY_HOVER = "#A48BE6"
    SECONDARY_PRESSED = "#6F55B0"

    DANGER = "#EF5B4C"
    DANGER_HOVER = "#FF7A6C"
    DANGER_PRESSED = "#C64334"

    SUCCESS = "#3FBF7F"

    TEXT = "#F5FAFF"
    TEXT_MUTED = "#9FB6CB"
    TEXT_DIM = "#6C8398"
    TEXT_ON_LIGHT = "#0A1826"

    CARD_FACE = "#F2F7FC"
    CARD_FACE_EDGE = "#C7D8E8"
    CARD_BACK_EDGE = "#1B4A63"
    CARD_MATCHED_EDGE = "#FFC24B"
    CARD_HOVER_EDGE = "#7FE3D8"
    CARD_HIDDEN_SCRIM = "#0B2233"

    SCRIM = "#04101C"
    OVERLAY = "#04101C"


# Sizes below are design pixels at the reference resolution and are scaled by
# Theme for the current window.
REFERENCE_WIDTH = 1440
REFERENCE_HEIGHT = 900
MIN_SCALE = 0.60
MAX_SCALE = 1.65

TITLE_SIZE = 64
SUBTITLE_SIZE = 24
HEADING_SIZE = 34
SUBHEADING_SIZE = 24
BODY_SIZE = 17
SMALL_SIZE = 14
TINY_SIZE = 12
MENU_BUTTON_SIZE = 21
HUD_LABEL_SIZE = 13
HUD_VALUE_SIZE = 25
RESULT_VALUE_SIZE = 44
DIFFICULTY_BUTTON_SIZE = 19

# Card geometry: the supplied card back is 768x1024, so width is 0.75 of height.
CARD_ASPECT_RATIO = 0.75
CARD_GAP = 16
CARD_RADIUS = 18
CARD_BORDER_WIDTH = 3
CARD_MATCHED_BORDER_WIDTH = 6
CARD_FACE_PADDING = 0.06
CARD_HOVER_LIFT = 6
BOARD_MAX_WIDTH = 1150
BOARD_MAX_HEIGHT = 600

# Animation and refresh timing in milliseconds.
FLIP_FRAME_MS = 16
FLIP_STEPS = 9
FLIP_DURATION_MS = FLIP_FRAME_MS * FLIP_STEPS
TIMER_REFRESH_MS = 250
RESIZE_DEBOUNCE_MS = 140
TOAST_DURATION_MS = 2400

# Layout values.
PANEL_RADIUS = 28
ROW_RADIUS = 14
MENU_BUTTON_WIDTH = 360
MENU_BUTTON_HEIGHT = 64
SMALL_BUTTON_WIDTH = 200
SMALL_BUTTON_HEIGHT = 54
CONTENT_MARGIN = 56
ROW_HEIGHT = 54
SCROLLBAR_WIDTH = 10


@dataclass(frozen=True)
class ButtonStyle:
    """Describe one visual variant of a drawn button."""

    fill: str
    fill_hover: str
    fill_pressed: str
    text: str
    border: str
    border_hover: str
    radius: int
    height: int
    width: int
    font_size: int
    border_width: int = 2
    icon_size: int = 26


BUTTON_STYLES = {
    "primary": ButtonStyle(
        fill=Palette.PRIMARY,
        fill_hover=Palette.PRIMARY_HOVER,
        fill_pressed=Palette.PRIMARY_PRESSED,
        text=Palette.PRIMARY_TEXT,
        border=Palette.PRIMARY_HOVER,
        border_hover=Palette.TEXT,
        radius=18,
        height=MENU_BUTTON_HEIGHT,
        width=MENU_BUTTON_WIDTH,
        font_size=MENU_BUTTON_SIZE,
    ),
    "accent": ButtonStyle(
        fill=Palette.ACCENT,
        fill_hover=Palette.ACCENT_HOVER,
        fill_pressed=Palette.ACCENT_PRESSED,
        text=Palette.ACCENT_TEXT,
        border=Palette.ACCENT_HOVER,
        border_hover=Palette.TEXT,
        radius=18,
        height=MENU_BUTTON_HEIGHT,
        width=MENU_BUTTON_WIDTH,
        font_size=MENU_BUTTON_SIZE,
    ),
    "ghost": ButtonStyle(
        fill=Palette.PANEL_LIGHT,
        fill_hover=Palette.PANEL_BORDER,
        fill_pressed=Palette.PANEL,
        text=Palette.TEXT,
        border=Palette.PANEL_BORDER,
        border_hover=Palette.PRIMARY,
        radius=18,
        height=MENU_BUTTON_HEIGHT,
        width=MENU_BUTTON_WIDTH,
        font_size=MENU_BUTTON_SIZE,
    ),
    "danger": ButtonStyle(
        fill=Palette.DANGER,
        fill_hover=Palette.DANGER_HOVER,
        fill_pressed=Palette.DANGER_PRESSED,
        text=Palette.TEXT,
        border=Palette.DANGER_HOVER,
        border_hover=Palette.TEXT,
        radius=18,
        height=MENU_BUTTON_HEIGHT,
        width=MENU_BUTTON_WIDTH,
        font_size=MENU_BUTTON_SIZE,
    ),
    "small": ButtonStyle(
        fill=Palette.PANEL_LIGHT,
        fill_hover=Palette.PANEL_BORDER,
        fill_pressed=Palette.PANEL,
        text=Palette.TEXT,
        border=Palette.PANEL_BORDER,
        border_hover=Palette.PRIMARY,
        radius=16,
        height=SMALL_BUTTON_HEIGHT,
        width=SMALL_BUTTON_WIDTH,
        font_size=DIFFICULTY_BUTTON_SIZE,
        icon_size=24,
    ),
    "small_primary": ButtonStyle(
        fill=Palette.PRIMARY,
        fill_hover=Palette.PRIMARY_HOVER,
        fill_pressed=Palette.PRIMARY_PRESSED,
        text=Palette.PRIMARY_TEXT,
        border=Palette.PRIMARY_HOVER,
        border_hover=Palette.TEXT,
        radius=16,
        height=SMALL_BUTTON_HEIGHT,
        width=SMALL_BUTTON_WIDTH,
        font_size=DIFFICULTY_BUTTON_SIZE,
        icon_size=24,
    ),
    "link": ButtonStyle(
        fill=Palette.PANEL,
        fill_hover=Palette.PANEL_LIGHT,
        fill_pressed=Palette.INK_SOFT,
        text=Palette.TEXT_MUTED,
        border=Palette.PANEL,
        border_hover=Palette.PRIMARY,
        radius=14,
        height=44,
        width=160,
        font_size=SMALL_SIZE,
        border_width=1,
        icon_size=20,
    ),
}


@dataclass(frozen=True)
class Fonts:
    """Build Tk font tuples in pixels from design sizes."""

    heading_family: str
    body_family: str
    scale: float

    def heading(self, size: int, weight: str = "bold") -> tuple[str, int, str]:
        """Return a heading font at the given design size."""
        return (self.heading_family, self.__pixels(size), weight)

    def body(self, size: int, weight: str = "normal") -> tuple[str, int, str]:
        """Return a body font at the given design size."""
        return (self.body_family, self.__pixels(size), weight)

    def __pixels(self, size: int) -> int:
        """Scale a design size to whole pixels, never below 8."""
        return -max(8, int(round(size * self.scale)))


_resolved_families: dict[str, str] = {}


def scale_for(width: int, height: int) -> float:
    """Return a bounded scale factor for the window size."""
    if width <= 1 or height <= 1:
        return 1.0
    factor = min(width / REFERENCE_WIDTH, height / REFERENCE_HEIGHT)
    return max(MIN_SCALE, min(MAX_SCALE, factor))


class Theme:
    """Bundle the scaled fonts and spacing for one window size."""

    def __init__(self, width: int, height: int) -> None:
        """Resolve fonts for the supplied size."""
        self.width = width
        self.height = height
        self.scale = scale_for(width, height)
        self.fonts = Fonts(
            heading_family=resolve_family(HEADING_FALLBACKS),
            body_family=resolve_family(BODY_FALLBACKS),
            scale=self.scale,
        )

    def px(self, value: float) -> int:
        """Scale a design pixel value."""
        return max(1, int(round(value * self.scale)))

    def button(self, style: str) -> ButtonStyle:
        """Return the named button style."""
        return BUTTON_STYLES[style]


def resolve_family(candidates: tuple[str, ...]) -> str:
    """Return the first candidate Tk actually offers, else the first name."""
    key = "|".join(candidates)
    if key in _resolved_families:
        return _resolved_families[key]

    try:
        available = set(tkinter_font.families())
    except (RuntimeError, tkinter.TclError):  # no Tk root yet, or no display
        return candidates[0]

    chosen = candidates[0]
    for name in candidates:
        if name in available:
            chosen = name
            break
    _resolved_families[key] = chosen
    return chosen


_fonts_registered = False


def register_fonts() -> list[str]:
    """Make the bundled font files visible to Tk, best effort.

    Windows registers the files privately for this process. Linux copies them
    into the user font directory and refreshes the font cache. Anything that
    fails is reported back as text and the interface falls back to a system
    font, so this never stops the game.
    """
    global _fonts_registered
    if _fonts_registered:
        return []

    problems: list[str] = []
    if sys.platform.startswith("win"):
        for path in (HEADING_FONT_FILE, BODY_FONT_FILE):
            try:
                if path.is_file():
                    ctypes.windll.gdi32.AddFontResourceExW(str(path), 0x10, 0)
                else:
                    problems.append(f"Missing font file: {path.name}")
            except Exception as error:  # pragma: no cover - Windows only
                problems.append(f"Could not register {path.name}: {error}")
        return problems

    if sys.platform.startswith("linux"):
        try:
            target = Path.home() / ".local" / "share" / "fonts"
            target.mkdir(parents=True, exist_ok=True)
            copied = False
            for path in (HEADING_FONT_FILE, BODY_FONT_FILE):
                if not path.is_file():
                    problems.append(f"Missing font file: {path.name}")
                    continue
                destination = target / path.name
                if not destination.is_file():
                    destination.write_bytes(path.read_bytes())
                    copied = True
            if copied:
                subprocess.run(
                    ["fc-cache", "-f"], check=False, capture_output=True, timeout=30
                )
        except Exception as error:  # pragma: no cover - environment dependent
            problems.append(f"Could not install fonts: {error}")
        _fonts_registered = True
        return problems

    return problems
