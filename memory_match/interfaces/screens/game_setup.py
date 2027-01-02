"""Draw the game setup screen: player name and difficulty."""

from __future__ import annotations

import tkinter as tk

from memory_match import config
from memory_match.core.player import Player
from memory_match.interfaces import theme
from memory_match.interfaces.screens.base import BaseScreen
from memory_match.interfaces.theme import Palette


DIFFICULTIES = ("easy", "medium", "hard")


class GameSetupScreen(BaseScreen):
    """Collect a name and a difficulty, then start a round."""

    background = "main_menu"

    def __init__(self, app) -> None:
        """Prepare the setup state."""
        super().__init__(app)
        self.difficulty = "easy"
        self._entry: tk.Entry | None = None
        self._entry_text = ""
        self._error_item = 0
        self._difficulty_buttons: list = []
        self._confirming = False
        self._pending_player = None
        self._confirm_items: list[int] = []
        self._confirm_buttons: list = []
        self._overlay_reference = None
        self._entry_geometry: tuple[int, int, int, int] | None = None

    def on_hide(self) -> None:
        """Remember what was typed in case the screen is rebuilt."""
        if self._entry is not None and self._entry.winfo_exists():
            self._entry_text = self._entry.get()
        self.close_confirmation()
        super().on_hide()

    # -- drawing -------------------------------------------------------------

    def render(self, width: int, height: int) -> None:
        """Draw the form."""
        self.begin_render(width, height)
        self.draw_background()
        self._difficulty_buttons = []
        self._confirm_items = []
        self._confirm_buttons = []
        self._confirming = False

        panel_width = min(self.theme.px(780), int(width * 0.86))
        panel_height = min(self.theme.px(560), int(height * 0.9))
        panel_x = (width - panel_width) / 2
        panel_y = (height - panel_height) / 2
        self.panel(panel_x, panel_y, panel_width, panel_height)

        padding = self.theme.px(44)
        content_width = panel_width - 2 * padding
        cursor = panel_y + self.theme.px(36)

        self.text(
            width // 2,
            cursor,
            "New Game",
            self.theme.fonts.heading(theme.HEADING_SIZE),
            anchor="n",
        )
        cursor += self.theme.px(62)

        self.text(
            panel_x + padding,
            cursor,
            "Player name",
            self.theme.fonts.body(theme.SMALL_SIZE, "bold"),
            Palette.TEXT_MUTED,
            anchor="nw",
        )
        cursor += self.theme.px(26)

        entry_height = self.theme.px(52)
        entry_x = panel_x + padding
        self.panel(
            entry_x,
            cursor,
            content_width,
            entry_height,
            radius=14,
            fill=Palette.INK_SOFT,
            border=Palette.PANEL_BORDER,
            border_width=2,
            shadow=False,
        )
        self._entry = self.__create_entry(
            entry_x + self.theme.px(14),
            cursor + self.theme.px(4),
            content_width - self.theme.px(28),
            entry_height - self.theme.px(8),
        )
        cursor += entry_height + self.theme.px(8)

        self._error_item = self.text(
            width // 2,
            cursor + self.theme.px(12),
            "",
            self.theme.fonts.body(theme.SMALL_SIZE),
            Palette.DANGER,
            width=content_width,
            anchor="n",
        )
        cursor += self.theme.px(40)

        self.text(
            panel_x + padding,
            cursor,
            "Difficulty",
            self.theme.fonts.body(theme.SMALL_SIZE, "bold"),
            Palette.TEXT_MUTED,
            anchor="nw",
        )
        cursor += self.theme.px(26)

        card_height = self.theme.px(116)
        gap = self.theme.px(16)
        card_width = (content_width - 2 * gap) / 3
        for index, name in enumerate(DIFFICULTIES):
            self._difficulty_buttons.append(
                self.button(
                    entry_x + index * (card_width + gap),
                    cursor,
                    card_width,
                    card_height,
                    self.__difficulty_label(name),
                    lambda key=name: self.select_difficulty(key),
                    "primary" if name == self.difficulty else "ghost",
                )
            )
        cursor += card_height + self.theme.px(30)

        start_width = self.theme.px(280)
        start_height = self.theme.px(60)
        self.button(
            (width - start_width) / 2,
            cursor,
            start_width,
            start_height,
            "Start",
            self.start_game,
            "accent",
            "play",
        )

        back_width = self.theme.px(150)
        back_height = self.theme.px(46)
        self.button(
            self.theme.px(26),
            self.theme.px(22),
            back_width,
            back_height,
            "Back",
            lambda: self.app.show_screen("main_menu"),
            "link",
            "back",
        )

        if self._pending_player is not None:
            # A resize redraws the screen, so put the question back without
            # playing its effect a second time.
            self.show_confirmation(self._pending_player, play_sound=False)

    def __difficulty_label(self, name: str) -> str:
        """Describe a difficulty using the configured board size."""
        settings = config.DIFFICULTY_SETTINGS[name]
        rows, columns = settings["rows"], settings["columns"]
        pairs = rows * columns // 2
        return f"{name.title()}\n{rows} x {columns}\n{pairs} pairs"

    def __create_entry(self, x: float, y: float, width: float, height: float) -> tk.Entry:
        """Place the real entry widget over the drawn field."""
        entry = tk.Entry(
            self,
            font=self.theme.fonts.body(theme.BODY_SIZE + 3),
            bg=Palette.INK_SOFT,
            fg=Palette.TEXT,
            insertbackground=Palette.PRIMARY,
            disabledbackground=Palette.INK_SOFT,
            relief="flat",
            justify="center",
            highlightthickness=0,
            bd=0,
        )
        self._entry_geometry = (int(x), int(y), int(width), int(height))
        entry.place(x=int(x), y=int(y), width=int(width), height=int(height))
        entry.insert(0, self._entry_text)
        entry.bind("<Return>", lambda _event: self.start_game())
        entry.bind("<Key>", lambda _event: self.clear_error())
        entry.focus_set()
        self.track_child(entry)
        return entry

    # -- actions -------------------------------------------------------------

    def select_difficulty(self, name: str) -> None:
        """Highlight the chosen difficulty."""
        if name == self.difficulty:
            return
        self.difficulty = name
        self.__refresh_difficulty_buttons()

    def __refresh_difficulty_buttons(self) -> None:
        """Redraw the three difficulty buttons in their new states."""
        if not self._difficulty_buttons:
            return
        first = self._difficulty_buttons[0]
        x, y = first.x, first.y
        width, height = first.width, first.height
        gap = self.theme.px(16)
        for button in self._difficulty_buttons:
            button.destroy()
        self._difficulty_buttons = []
        for index, name in enumerate(DIFFICULTIES):
            self._difficulty_buttons.append(
                self.button(
                    x + index * (width + gap),
                    y,
                    width,
                    height,
                    self.__difficulty_label(name),
                    lambda key=name: self.select_difficulty(key),
                    "primary" if name == self.difficulty else "ghost",
                )
            )

    def start_game(self) -> None:
        """Validate the name with Player, then ask before dealing the board."""
        if self._confirming:
            return
        raw_name = ""
        if self._entry is not None and self._entry.winfo_exists():
            raw_name = self._entry.get()
        try:
            player = Player(raw_name)
        except (TypeError, ValueError) as error:
            self.show_error(str(error))
            return
        self.clear_error()
        self._entry_text = raw_name
        self.show_confirmation(player)

    # -- confirmation --------------------------------------------------------

    def show_confirmation(self, player, play_sound: bool = True) -> None:
        """Ask whether to start, over a dimmed setup screen."""
        if self._confirming:
            return
        self._confirming = True
        self._pending_player = player
        if self._entry is not None and self._entry.winfo_exists():
            self._entry.configure(state="disabled")
        self.__show_entry(False)
        if play_sound:
            self.app.audio.play_effect("ready_prompt")

        width, height = self.width, self.height
        self._overlay_reference = self.app.assets.overlay(width, height)
        self._confirm_items.append(
            self.canvas.create_image(
                0, 0, image=self._overlay_reference, anchor="nw", tags="dialog"
            )
        )

        panel_width = min(self.theme.px(580), int(width * 0.82))
        panel_height = self.theme.px(280)
        x = (width - panel_width) / 2
        y = (height - panel_height) / 2
        self.panel(x, y, panel_width, panel_height, shadow=True, tag="dialog")

        settings = config.DIFFICULTY_SETTINGS[self.difficulty]
        pairs = settings["rows"] * settings["columns"] // 2
        self._confirm_items.append(
            self.text(
                width // 2,
                y + panel_height * 0.22,
                "Start the game?",
                self.theme.fonts.heading(theme.HEADING_SIZE),
            )
        )
        self._confirm_items.append(
            self.text(
                width // 2,
                y + panel_height * 0.42,
                f"{player.name}  -  {self.difficulty.title()}",
                self.theme.fonts.body(theme.SUBHEADING_SIZE),
                Palette.TEXT_MUTED,
            )
        )
        self._confirm_items.append(
            self.text(
                width // 2,
                y + panel_height * 0.56,
                f"{settings['rows']} x {settings['columns']} board, {pairs} pairs",
                self.theme.fonts.body(theme.SMALL_SIZE),
                Palette.TEXT_DIM,
            )
        )

        button_width = self.theme.px(190)
        button_height = self.theme.px(theme.SMALL_BUTTON_HEIGHT)
        gap = self.theme.px(18)
        buttons_y = y + panel_height - button_height - self.theme.px(28)
        self._confirm_buttons.append(
            self.button(
                width / 2 - button_width - gap / 2,
                buttons_y,
                button_width,
                button_height,
                "Start",
                self.confirm_start,
                "accent",
                "play",
            )
        )
        self._confirm_buttons.append(
            self.button(
                width / 2 + gap / 2,
                buttons_y,
                button_width,
                button_height,
                "Cancel",
                self.cancel_confirmation,
                "ghost",
            )
        )

    def confirm_start(self) -> None:
        """Play the confirmation effect and deal the board."""
        player = self._pending_player
        if player is None:
            return
        self.close_confirmation()
        self.app.audio.play_effect("ready_confirm")
        self.app.start_game(player, self.difficulty)

    def cancel_confirmation(self) -> None:
        """Close the question and stay on the setup screen."""
        self.close_confirmation()

    def close_confirmation(self) -> None:
        """Remove the dialog and give the name field back."""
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
        self._pending_player = None
        if self._entry is not None and self._entry.winfo_exists():
            self._entry.configure(state="normal")
        self.__show_entry(True)
        if self._entry is not None and self._entry.winfo_exists():
            self._entry.focus_set()

    def __show_entry(self, visible: bool) -> None:
        """Hide the real entry while a dialog covers it, then put it back."""
        if self._entry is None or not self._entry.winfo_exists():
            return
        if not visible:
            self._entry.place_forget()
            return
        if self._entry_geometry is None:
            return
        x, y, width, height = self._entry_geometry
        self._entry.place(x=x, y=y, width=width, height=height)

    def clear_error(self) -> None:
        """Remove a validation message."""
        if self._error_item:
            self.canvas.itemconfigure(self._error_item, text="")

    def show_error(self, message: str) -> None:
        """Show a validation message under the name field."""
        if self._error_item:
            self.canvas.itemconfigure(self._error_item, text=message)
