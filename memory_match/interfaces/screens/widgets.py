"""Provide the drawn widgets every screen shares.

Rounded buttons, toggles, sliders and the scrollable list behind the
leaderboard. They know about colours, geometry and mouse events, never about a
game rule, so a screen can lay them out without any of them reaching into the
game.
"""

from __future__ import annotations

import tkinter as tk
from typing import TYPE_CHECKING, Callable

from memory_match.interfaces import theme
from memory_match.interfaces.theme import Palette

if TYPE_CHECKING:  # pragma: no cover - import for type hints only
    from memory_match.interfaces.screens.base import BaseScreen


def clamp(value: float, low: float, high: float) -> float:
    """Keep a number inside a range."""
    return max(low, min(high, value))


class CanvasButton:
    """A rounded canvas button with hover and pressed states."""

    def __init__(
        self,
        screen: BaseScreen,
        x: float,
        y: float,
        width: float,
        height: float,
        text: str,
        command: Callable[[], None],
        style: str = "primary",
        icon: str | None = None,
        enabled: bool = True,
    ) -> None:
        """Draw the button on the screen canvas."""
        self.screen = screen
        self.canvas = screen.canvas
        self.assets = screen.app.assets
        self.theme = screen.theme
        self.x = int(x)
        self.y = int(y)
        self.width = max(1, int(width))
        self.height = max(1, int(height))
        self.text_value = text
        self.command = command
        self.style = theme.BUTTON_STYLES[style]
        self.style_name = style
        self.icon_name = icon
        self.enabled = bool(enabled)
        self.state = "normal"
        self._tag = f"button-{id(self)}"
        self._panel_item = 0
        self._text_item = 0
        self._icon_item = 0
        self._panel_reference = None
        self._icon_reference = None
        self._radius = int(min(self.theme.px(self.style.radius), self.height / 2))

        self.__bind()
        self.__build()

    # -- construction --------------------------------------------------------

    def __bind(self) -> None:
        """Attach the pointer handlers to the button tag."""
        self.canvas.tag_bind(self._tag, "<Enter>", self.__on_enter)
        self.canvas.tag_bind(self._tag, "<Leave>", self.__on_leave)
        self.canvas.tag_bind(self._tag, "<ButtonPress-1>", self.__on_press)
        self.canvas.tag_bind(self._tag, "<ButtonRelease-1>", self.__on_release)

    def __build(self) -> None:
        """Create the items that make up the button."""
        font = self.theme.fonts.heading(self.style.font_size)
        icon_size = self.theme.px(self.style.icon_size) if self.icon_name else 0
        text_width = self.screen.measure(self.text_value, font) if self.text_value else 0
        gap = self.theme.px(10) if icon_size and text_width else 0
        content_width = icon_size + gap + text_width
        start_x = self.x + (self.width - content_width) / 2
        center_y = self.y + self.height / 2

        self._panel_item = self.canvas.create_image(
            self.x, self.y, anchor="nw", tags=self._tag
        )
        if icon_size:
            self._icon_reference = self.assets.icon(self.icon_name, icon_size)
            self._icon_item = self.canvas.create_image(
                int(start_x),
                int(center_y),
                image=self._icon_reference,
                anchor="w",
                tags=self._tag,
            )
        if self.text_value:
            self._text_item = self.canvas.create_text(
                int(start_x + icon_size + gap),
                int(center_y),
                text=self.text_value,
                font=font,
                anchor="w",
                tags=self._tag,
            )
        self.__apply_state()

    # -- state ---------------------------------------------------------------

    def __state_colours(self) -> tuple[str, str, str]:
        """Return the fill, border and text colours for the current state."""
        style = self.style
        if not self.enabled:
            return Palette.PANEL, Palette.PANEL_BORDER, Palette.TEXT_DIM
        if self.state == "hover":
            return style.fill_hover, style.border_hover, style.text
        if self.state == "pressed":
            return style.fill_pressed, style.border_hover, style.text
        return style.fill, style.border, style.text

    def __apply_state(self) -> None:
        """Repaint the button without recreating its items."""
        fill, border, text_colour = self.__state_colours()
        self._panel_reference = self.assets.panel(
            self.width,
            self.height,
            self._radius,
            fill,
            border,
            int(self.theme.px(self.style.border_width)),
        )
        self.canvas.itemconfigure(self._panel_item, image=self._panel_reference)
        if self._text_item:
            self.canvas.itemconfigure(self._text_item, fill=text_colour)
        if self._icon_item:
            self.canvas.itemconfigure(self._icon_item, state="normal" if self.enabled else "disabled")

    def __on_enter(self, _event: tk.Event) -> None:
        """Highlight the button."""
        if not self.enabled:
            return
        self.state = "hover"
        self.__apply_state()

    def __on_leave(self, _event: tk.Event) -> None:
        """Return to the resting look."""
        self.state = "normal"
        self.__apply_state()

    def __on_press(self, _event: tk.Event) -> None:
        """Show the pressed look."""
        if not self.enabled:
            return
        self.state = "pressed"
        self.__apply_state()

    def __on_release(self, event: tk.Event) -> None:
        """Run the command when the pointer is still over the button."""
        if not self.enabled:
            return
        inside = (
            self.x <= event.x <= self.x + self.width
            and self.y <= event.y <= self.y + self.height
        )
        self.state = "hover" if inside else "normal"
        self.__apply_state()
        if inside:
            self.invoke()

    # -- public --------------------------------------------------------------

    def invoke(self) -> None:
        """Call the button command if it is allowed."""
        if not self.enabled or self.command is None:
            return
        self.command()

    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable the button."""
        self.enabled = bool(enabled)
        self.state = "normal"
        self.__apply_state()

    def set_text(self, text: str) -> None:
        """Change the label."""
        self.text_value = text
        self.canvas.delete(self._tag)
        self.__build()

    def destroy(self) -> None:
        """Remove the button from the canvas."""
        self.canvas.delete(self._tag)


class CanvasToggle:
    """A pill switch drawn on a canvas."""

    def __init__(
        self,
        screen: BaseScreen,
        x: float,
        y: float,
        width: float,
        height: float,
        value: bool,
        on_change: Callable[[bool], None],
    ) -> None:
        """Draw the switch in its current state."""
        self.screen = screen
        self.canvas = screen.canvas
        self.assets = screen.app.assets
        self.theme = screen.theme
        self.x = int(x)
        self.y = int(y)
        self.width = max(2, int(width))
        self.height = max(2, int(height))
        self.value = bool(value)
        self.on_change = on_change
        self._tag = f"toggle-{id(self)}"
        self._track_item = 0
        self._knob_item = 0
        self._track_reference = None
        self._knob_reference = None

        self.canvas.tag_bind(self._tag, "<Button-1>", self.__on_click)
        self.canvas.tag_bind(self._tag, "<Enter>", lambda _event: self.canvas.configure(cursor="hand2"))
        self.canvas.tag_bind(self._tag, "<Leave>", lambda _event: self.canvas.configure(cursor=""))
        self.__build()

    def __build(self) -> None:
        """Draw the track and the knob."""
        radius = self.height // 2
        knob = self.height - self.theme.px(8)
        track_fill = Palette.PRIMARY if self.value else Palette.PANEL_BORDER
        track_border = Palette.PRIMARY_HOVER if self.value else Palette.PANEL_BORDER

        self._track_reference = self.assets.panel(
            self.width, self.height, radius, track_fill, track_border, self.theme.px(2)
        )
        self._knob_reference = self.assets.circle(knob, Palette.TEXT)
        knob_x = self.x + (self.width - knob - self.theme.px(4) if self.value else self.theme.px(4))

        self._track_item = self.canvas.create_image(
            self.x, self.y, image=self._track_reference, anchor="nw", tags=self._tag
        )
        self._knob_item = self.canvas.create_image(
            int(knob_x), int(self.y + self.theme.px(4)), image=self._knob_reference, anchor="nw", tags=self._tag
        )

    def __on_click(self, _event: tk.Event) -> None:
        """Flip the switch and report the new value."""
        self.value = not self.value
        self.canvas.delete(self._tag)
        self.__build()
        if self.on_change is not None:
            self.on_change(self.value)

    def set_value(self, value: bool) -> None:
        """Set the switch without calling back."""
        self.value = bool(value)
        self.canvas.delete(self._tag)
        self.__build()

    def destroy(self) -> None:
        """Remove the switch from the canvas."""
        self.canvas.delete(self._tag)


class CanvasSlider:
    """A horizontal slider drawn on a canvas."""

    def __init__(
        self,
        screen: BaseScreen,
        x: float,
        y: float,
        width: float,
        height: float,
        value: float,
        on_change: Callable[[float], None],
    ) -> None:
        """Draw the slider for a value between 0 and 1."""
        self.screen = screen
        self.canvas = screen.canvas
        self.assets = screen.app.assets
        self.theme = screen.theme
        self.x = int(x)
        self.y = int(y)
        self.width = max(10, int(width))
        self.height = max(6, int(height))
        self.value = clamp(float(value), 0.0, 1.0)
        self.on_change = on_change
        self._tag = f"slider-{id(self)}"
        self._track_item = 0
        self._fill_item = 0
        self._knob_item = 0
        self._references: list = []

        self.canvas.tag_bind(self._tag, "<Button-1>", self.__on_press)
        self.canvas.tag_bind(self._tag, "<B1-Motion>", self.__on_drag)
        self.__build()

    def __build(self) -> None:
        """Draw the track, the filled part and the knob."""
        self.canvas.delete(self._tag)
        track_height = max(4, self.theme.px(8))
        track_y = self.y + (self.height - track_height) / 2
        knob = max(10, self.theme.px(22))
        radius = track_height // 2

        track = self.assets.panel(self.width, track_height, radius, Palette.PANEL_BORDER, None, 0)
        filled_width = max(1, int(self.width * self.value))
        filled = self.assets.panel(filled_width, track_height, radius, Palette.PRIMARY, None, 0)
        knob_image = self.assets.circle(knob, Palette.TEXT, Palette.PRIMARY)

        self._references = [track, filled, knob_image]
        self.canvas.create_image(self.x, int(track_y), image=track, anchor="nw", tags=self._tag)
        self.canvas.create_image(self.x, int(track_y), image=filled, anchor="nw", tags=self._tag)
        knob_x = self.x + filled_width - knob / 2
        self.canvas.create_image(
            int(knob_x), int(self.y + self.height / 2), image=knob_image, anchor="center", tags=self._tag
        )

    def __position_to_value(self, event_x: int) -> float:
        """Convert a pointer position to a value."""
        return clamp((event_x - self.x) / self.width, 0.0, 1.0)

    def __on_press(self, event: tk.Event) -> None:
        """Jump to the clicked position."""
        self.__update(self.__position_to_value(event.x))

    def __on_drag(self, event: tk.Event) -> None:
        """Follow the pointer while dragging."""
        self.__update(self.__position_to_value(event.x))

    def __update(self, value: float) -> None:
        """Store the new value, redraw and report it."""
        if abs(value - self.value) < 0.001:
            return
        self.value = value
        self.__build()
        if self.on_change is not None:
            self.on_change(self.value)

    def set_value(self, value: float) -> None:
        """Set the value without calling back."""
        self.value = clamp(float(value), 0.0, 1.0)
        self.__build()

    def destroy(self) -> None:
        """Remove the slider from the canvas."""
        self.canvas.delete(self._tag)


class ScrollList:
    """A scrollable column of drawn rows, used by the leaderboard."""

    def __init__(
        self,
        screen: BaseScreen,
        x: float,
        y: float,
        width: float,
        height: float,
        background: str = Palette.PANEL,
    ) -> None:
        """Create the list canvas and its scrollbar."""
        self.screen = screen
        self.x, self.y = int(x), int(y)
        self.width = max(20, int(width))
        self.height = max(20, int(height))
        bar_width = max(6, screen.theme.px(theme.SCROLLBAR_WIDTH))

        self.canvas = tk.Canvas(
            screen,
            width=self.width,
            height=self.height,
            bg=background,
            bd=0,
            highlightthickness=0,
            takefocus=0,
        )
        self.canvas.place(x=self.x, y=self.y, width=self.width, height=self.height)
        screen.track_child(self.canvas)

        self.bar = tk.Canvas(
            screen,
            width=bar_width,
            height=self.height,
            bg=background,
            bd=0,
            highlightthickness=0,
            takefocus=0,
        )
        self.bar.place(
            x=self.x + self.width + screen.theme.px(4),
            y=self.y,
            width=bar_width,
            height=self.height,
        )
        screen.track_child(self.bar)

        self._bar_width = bar_width
        self._background = background
        self._thumb_tag = "thumb"
        self._content_height = 0

        for widget in (self.canvas, self.bar):
            widget.bind("<MouseWheel>", self.__on_wheel)
            widget.bind("<Button-4>", self.__on_wheel)
            widget.bind("<Button-5>", self.__on_wheel)
        self.bar.tag_bind(self._thumb_tag, "<B1-Motion>", self.__on_thumb_drag)
        self.bar.tag_bind(self._thumb_tag, "<Button-1>", self.__on_thumb_drag)

    # -- content -------------------------------------------------------------

    def clear(self) -> None:
        """Remove every drawn row."""
        self.canvas.delete("all")
        self.canvas.yview_moveto(0)
        self.__draw_thumb()

    def add_row(self, y: float, height: float, fill: str, radius: float) -> tuple[int, int]:
        """Draw one row panel and return its top and bottom coordinates."""
        panel = self.screen.app.assets.panel(
            self.width, int(height), int(radius), fill, None, 0
        )
        self.canvas.create_image(0, int(y), image=panel, anchor="nw", tags="row")
        return int(y), int(y + height)

    def text(self, x: float, y: float, content: str, font: tuple, fill: str, anchor: str = "w") -> int:
        """Draw text inside the list."""
        return self.canvas.create_text(
            int(x), int(y), text=content, font=font, fill=fill, anchor=anchor, tags="row"
        )

    def finish(self, content_height: float) -> None:
        """Set the scrollable area after the rows are drawn."""
        self._content_height = max(self.height, int(content_height))
        self.canvas.configure(scrollregion=(0, 0, self.width, self._content_height))
        self.__draw_thumb()

    # -- scrolling -----------------------------------------------------------

    def __on_wheel(self, event: tk.Event) -> str:
        """Scroll with the wheel, on Windows, macOS and Linux."""
        if self._content_height <= self.height:
            return "break"
        if getattr(event, "num", None) == 4:
            step = -1
        elif getattr(event, "num", None) == 5:
            step = 1
        else:
            delta = getattr(event, "delta", 0)
            step = -1 if delta > 0 else 1
        self.canvas.yview_scroll(step, "units")
        self.__draw_thumb()
        return "break"

    def __on_thumb_drag(self, event: tk.Event) -> None:
        """Move the list to follow the thumb."""
        if self._content_height <= self.height:
            return
        ratio = clamp(event.y / max(1, self.height), 0.0, 1.0)
        self.canvas.yview_moveto(ratio)
        self.__draw_thumb()

    def __draw_thumb(self) -> None:
        """Repaint the scrollbar thumb for the current position."""
        self.bar.delete(self._thumb_tag)
        if self._content_height <= self.height:
            return
        try:
            first, last = self.canvas.yview()
        except tk.TclError:
            return
        top = int(first * self.height)
        bottom = int(last * self.height)
        thumb_height = max(self.screen.theme.px(28), bottom - top)
        top = min(top, self.height - thumb_height)
        image = self.screen.app.assets.panel(
            self._bar_width, thumb_height, self._bar_width // 2, Palette.PANEL_BORDER, None, 0
        )
        self.bar.create_image(0, max(0, top), image=image, anchor="nw", tags=self._thumb_tag)
        self._thumb_reference = image

    def destroy(self) -> None:
        """Remove both canvases."""
        for widget in (self.canvas, self.bar):
            try:
                widget.destroy()
            except tk.TclError:
                pass
