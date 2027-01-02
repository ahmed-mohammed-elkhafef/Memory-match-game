"""Draw the main menu with the logo and the five navigation buttons."""

from __future__ import annotations

import tkinter as tk

from memory_match.interfaces import theme
from memory_match.interfaces.screens.base import BaseScreen
from memory_match.interfaces.theme import Palette


MENU_ITEMS = (
    ("New Game", "play", "primary"),
    ("Leaderboard", "trophy", "ghost"),
    ("Settings", "settings", "ghost"),
    ("How to Play", "help", "ghost"),
    ("Exit", "exit", "danger"),
)


class MainMenuScreen(BaseScreen):
    """Show the title screen."""

    background = "main_menu"

    def __init__(self, app) -> None:
        """Prepare the menu state."""
        super().__init__(app)
        self._buttons: list = []
        self._logo_reference = None
        self._confirm_items: list[int] = []
        self._overlay_reference = None
        self._confirm_buttons: list = []
        self._confirming = False

    def on_hide(self) -> None:
        """Drop the confirmation overlay before leaving."""
        self.close_confirmation()
        super().on_hide()

    # -- drawing -------------------------------------------------------------

    def render(self, width: int, height: int) -> None:
        """Draw the logo and the menu buttons."""
        self.begin_render(width, height)
        self.draw_background()
        self._confirm_items = []
        self._confirm_buttons = []
        self._confirming = False
        self._buttons = []

        logo_width = min(int(width * 0.42), self.theme.px(600))
        logo = self.app.assets.logo(max(120, logo_width))
        self._logo_reference = logo
        logo_y = int(height * 0.13)
        self.canvas.create_image(width // 2, logo_y, image=logo, anchor="center")

        self.text(
            width // 2,
            logo_y + logo.height() // 2 + self.theme.px(18),
            "Match the monsters, clear the board, climb the leaderboard.",
            self.theme.fonts.body(theme.SUBTITLE_SIZE),
            Palette.TEXT_MUTED,
        )

        button_width = min(self.theme.px(theme.MENU_BUTTON_WIDTH), int(width * 0.5))
        button_height = self.theme.px(theme.MENU_BUTTON_HEIGHT)
        gap = self.theme.px(14)
        total = len(MENU_ITEMS) * button_height + (len(MENU_ITEMS) - 1) * gap
        start_y = max(logo_y + logo.height() // 2 + self.theme.px(56), (height - total) / 2 + self.theme.px(40))
        if start_y + total > height - self.theme.px(20):
            start_y = height - total - self.theme.px(20)

        for index, (label, icon, style) in enumerate(MENU_ITEMS):
            x = (width - button_width) / 2
            y = start_y + index * (button_height + gap)
            command = self.__exit_command if label == "Exit" else self.__command_for(label)
            self._buttons.append(
                self.button(x, y, button_width, button_height, label, command, style, icon)
            )

        self.text(
            self.theme.px(24),
            height - self.theme.px(18),
            "F11 or Esc leaves fullscreen",
            self.theme.fonts.body(theme.TINY_SIZE),
            Palette.TEXT_DIM,
            anchor="sw",
        )

        notice = self.app.audio.status_message
        if notice:
            self.text(
                width // 2,
                height - self.theme.px(46),
                notice,
                self.theme.fonts.body(theme.SMALL_SIZE),
                Palette.DANGER,
                anchor="s",
                width=int(width * 0.8),
            )

    def __command_for(self, label: str):
        """Return the navigation callback for a menu entry."""
        actions = {
            "New Game": lambda: self.app.show_screen("game_setup"),
            "Leaderboard": lambda: self.app.show_screen("leaderboard"),
            "Settings": lambda: self.app.show_screen("settings"),
            "How to Play": lambda: self.app.show_screen("how_to_play"),
        }
        return actions.get(label, lambda: None)

    # -- exit confirmation ---------------------------------------------------

    def __exit_command(self) -> None:
        """Ask before closing the game."""
        self.show_confirmation()

    def show_confirmation(self) -> None:
        """Draw a modal confirmation over the menu."""
        if self._confirming:
            return
        self._confirming = True
        width, height = self.width, self.height

        # A translucent sheet dims the menu without hiding it completely.
        self._overlay_reference = self.app.assets.overlay(width, height)
        self._confirm_items.append(
            self.canvas.create_image(0, 0, image=self._overlay_reference, anchor="nw")
        )
        panel_width = min(self.theme.px(560), int(width * 0.8))
        panel_height = self.theme.px(260)
        x = (width - panel_width) / 2
        y = (height - panel_height) / 2
        self.panel(x, y, panel_width, panel_height, shadow=True, tag="dialog")
        self._confirm_items.append(
            self.text(
                width // 2,
                y + panel_height * 0.32,
                "Leave the game?",
                self.theme.fonts.heading(theme.HEADING_SIZE),
            )
        )
        self._confirm_items.append(
            self.text(
                width // 2,
                y + panel_height * 0.5,
                "Your current round will not be saved.",
                self.theme.fonts.body(theme.BODY_SIZE),
                Palette.TEXT_MUTED,
            )
        )

        button_width = self.theme.px(190)
        button_height = self.theme.px(theme.SMALL_BUTTON_HEIGHT)
        gap = self.theme.px(18)
        buttons_y = y + panel_height - button_height - self.theme.px(28)
        left_x = width / 2 - button_width - gap / 2
        right_x = width / 2 + gap / 2

        self._confirm_buttons.append(
            self.button(
                left_x,
                buttons_y,
                button_width,
                button_height,
                "Yes, exit",
                self.app.close,
                "danger",
            )
        )
        self._confirm_buttons.append(
            self.button(
                right_x,
                buttons_y,
                button_width,
                button_height,
                "Stay",
                self.close_confirmation,
                "ghost",
            )
        )

    def close_confirmation(self) -> None:
        """Remove the confirmation overlay."""
        for item in self._confirm_items:
            try:
                self.canvas.delete(item)
            except tk.TclError:
                pass
        self._confirm_items = []
        self.canvas.delete("dialog")
        for button in self._confirm_buttons:
            button.destroy()
        self._confirm_buttons = []
        self._confirming = False
