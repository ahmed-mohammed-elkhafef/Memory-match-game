"""Hold the screen base class shared by every screen.

One screen is one Tk frame with one canvas: the background image, panels, text
and buttons are canvas items, while the few widgets that must accept typing or
scrolling (the name entry, the leaderboard list) are real Tk widgets placed on
top. The base class owns the canvas, the resize handling and the scheduled
callbacks. It knows no game rule.
"""

from __future__ import annotations

import tkinter as tk
import tkinter.font as tkinter_font
from typing import Callable

from memory_match.interfaces import theme
from memory_match.interfaces.screens.widgets import CanvasButton
from memory_match.interfaces.theme import Palette, Theme


class BaseScreen(tk.Frame):
    """Draw one screen on a canvas and own its scheduled callbacks."""

    background = "main_menu"

    def __init__(self, app) -> None:
        """Create the frame and its canvas."""
        super().__init__(app.root, bg=Palette.INK, bd=0, highlightthickness=0)
        self.app = app
        self.canvas = tk.Canvas(
            self, bg=Palette.INK, bd=0, highlightthickness=0, takefocus=0
        )
        self.canvas.pack(fill="both", expand=True)

        self.width = 0
        self.height = 0
        self.theme = Theme(theme.REFERENCE_WIDTH, theme.REFERENCE_HEIGHT)
        self._built_size = (0, 0)
        self._after_ids: set[str] = set()
        self._resize_job: str | None = None
        self._generation = 0
        self._children: list[tk.Widget] = []
        self._measure_cache: dict[tuple[str, int, str, str], int] = {}
        self._background_reference = None

        self.canvas.bind("<Configure>", self.__on_configure)

    # -- lifecycle -----------------------------------------------------------

    def on_show(self, **kwargs) -> None:
        """Called by the app once the screen is visible."""

    def on_hide(self) -> None:
        """Called by the app before another screen replaces this one."""
        self.cancel_callbacks()

    def destroy(self) -> None:
        """Cancel scheduled work before Tk tears the frame down."""
        self.cancel_callbacks()
        if self._resize_job is not None:
            try:
                self.after_cancel(self._resize_job)
            except (tk.TclError, ValueError):
                pass
            self._resize_job = None
        super().destroy()

    @property
    def generation(self) -> int:
        """Return a token that changes whenever the screen is redrawn."""
        return self._generation

    def invalidate(self) -> int:
        """Cancel scheduled work, invalidate old callbacks and return the token."""
        self.cancel_callbacks()
        self._generation += 1
        return self._generation

    # -- scheduling ----------------------------------------------------------

    def schedule(self, delay_ms: int, callback: Callable[[], None]) -> str | None:
        """Run a callback later, tracked so it can be cancelled."""
        job: dict[str, str] = {}

        def run() -> None:
            self._after_ids.discard(job.get("id", ""))
            if not self.winfo_exists():
                return
            callback()

        try:
            identifier = self.after(max(0, int(delay_ms)), run)
        except tk.TclError:
            return None
        job["id"] = identifier
        self._after_ids.add(identifier)
        return identifier

    def cancel_callbacks(self) -> None:
        """Cancel every callback this screen has scheduled."""
        for identifier in list(self._after_ids):
            try:
                self.after_cancel(identifier)
            except (tk.TclError, ValueError):
                pass
        self._after_ids.clear()

    def cancel(self, identifier: str | None) -> None:
        """Cancel one scheduled callback if it is still pending."""
        if not identifier:
            return
        try:
            self.after_cancel(identifier)
        except (tk.TclError, ValueError):
            pass
        self._after_ids.discard(identifier)

    # -- layout --------------------------------------------------------------

    def __on_configure(self, event: tk.Event) -> None:
        """Rebuild the layout once the window settles on a new size."""
        size = (int(event.width), int(event.height))
        if size == self._built_size or size[0] < 240 or size[1] < 200:
            return
        if self._resize_job is not None:
            try:
                self.after_cancel(self._resize_job)
            except (tk.TclError, ValueError):
                pass
        self._resize_job = self.after(
            theme.RESIZE_DEBOUNCE_MS, lambda: self.__apply_size(size)
        )

    def __apply_size(self, size: tuple[int, int]) -> None:
        """Store the new size and redraw."""
        self._resize_job = None
        if not self.winfo_exists():
            return
        self._built_size = size
        self.width, self.height = size
        self.theme = Theme(*size)
        self.render(*size)

    def render(self, width: int, height: int) -> None:
        """Draw the whole screen for the given size."""
        raise NotImplementedError

    def begin_render(self, width: int, height: int) -> None:
        """Clear the canvas and every child widget before redrawing."""
        self.invalidate()
        self.canvas.delete("all")
        self.clear_children()
        self.width, self.height = width, height
        self.theme = Theme(width, height)

    def clear_children(self) -> None:
        """Destroy the widgets placed over the canvas."""
        for child in self._children:
            try:
                child.destroy()
            except tk.TclError:
                pass
        self._children.clear()

    def track_child(self, widget: tk.Widget) -> tk.Widget:
        """Remember a placed widget so the next redraw removes it."""
        self._children.append(widget)
        return widget

    def measure(self, text: str, font: tuple) -> int:
        """Return the pixel width of a text string in a font."""
        family, size, weight = font
        key = (family, size, weight, text)
        cached = self._measure_cache.get(key)
        if cached is None:
            cached = tkinter_font.Font(font=font).measure(text)
            self._measure_cache[key] = cached
        return cached

    # -- drawing helpers -----------------------------------------------------

    def draw_background(self, name: str | None = None) -> None:
        """Fill the canvas with the scaled background artwork."""
        image = self.app.assets.background(name or self.background, self.width, self.height)
        self._background_reference = image
        self.canvas.create_image(0, 0, image=image, anchor="nw", tags="background")

    def panel(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        radius: float | None = None,
        fill: str = Palette.PANEL,
        border: str | None = Palette.PANEL_BORDER,
        border_width: float = 2,
        shadow: bool = True,
        tag: str | None = None,
    ) -> int:
        """Draw a rounded panel with an optional drop shadow.

        A tag lets a dialog remove the panel and its shadow together.
        """
        width, height = int(width), int(height)
        if width < 2 or height < 2:
            return 0
        radius = self.theme.px(theme.PANEL_RADIUS if radius is None else radius)
        radius = int(min(radius, width / 2, height / 2))
        tags = ("panel", tag) if tag else ("panel",)

        if shadow:
            offset = self.theme.px(6)
            shadow_image = self.app.assets.panel(
                width, height, radius, Palette.SHADOW, None, 0
            )
            self.canvas.create_image(
                int(x), int(y) + offset, image=shadow_image, anchor="nw", tags=tags
            )

        image = self.app.assets.panel(
            width,
            height,
            radius,
            fill,
            border,
            int(self.theme.px(border_width)) if border else 0,
        )
        return self.canvas.create_image(
            int(x), int(y), image=image, anchor="nw", tags=tags
        )

    def text(
        self,
        x: float,
        y: float,
        content: str,
        font: tuple,
        fill: str = Palette.TEXT,
        anchor: str = "center",
        width: int | None = None,
        justify: str = "center",
        tags: str | tuple | None = None,
    ) -> int:
        """Draw one text item."""
        return self.canvas.create_text(
            int(x),
            int(y),
            text=content,
            font=font,
            fill=fill,
            anchor=anchor,
            width=width,
            justify=justify,
            tags=tags,
        )

    def button(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        text: str,
        command: Callable[[], None],
        style: str = "primary",
        icon: str | None = None,
        enabled: bool = True,
    ) -> "CanvasButton":
        """Draw a button and return it."""
        return CanvasButton(
            self, x, y, width, height, text, command, style, icon, enabled
        )

    def icon_image(self, name: str, size: float):
        """Return an icon PhotoImage scaled for this screen."""
        return self.app.assets.icon(name, max(8, int(size)))
