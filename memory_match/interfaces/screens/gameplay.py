"""Draw the board, the live statistics and the card flip animation.

The screen never changes card state itself: every move is a call to
``Game.select_card`` and every displayed number is read back from the game.
"""

from __future__ import annotations

import math
import time
import tkinter as tk

from memory_match import config
from memory_match.core.game import Game
from memory_match.enums import CardState, GameStatus, SelectionResult
from memory_match.interfaces import theme
from memory_match.interfaces.formatting import format_duration
from memory_match.interfaces.screens.base import BaseScreen
from memory_match.interfaces.theme import Palette


class CardView:
    """Draw one card and animate the flip between its back and its face."""

    def __init__(self, screen: "GameplayScreen", card, x: float, y: float, width: float, height: float) -> None:
        """Create the canvas item for one card."""
        self.screen = screen
        self.canvas = screen.canvas
        self.assets = screen.app.assets
        self.theme = screen.theme
        self.card = card
        self.card_id = card.card_id
        self.x = int(x)
        self.y = int(y)
        self.width = max(4, int(width))
        self.height = max(4, int(height))
        self.tag = f"card-{self.card_id}"
        self.mode = "back"
        self._image_item = 0
        self._image_reference = None
        self._bindings_done = False
        self.__build()

    # -- construction --------------------------------------------------------

    def __build(self) -> None:
        """Create the image item and the pointer bindings."""
        self._image_item = self.canvas.create_image(
            self.x, self.y, anchor="nw", tags=(self.tag, "card")
        )
        if not self._bindings_done:
            self.canvas.tag_bind(self.tag, "<Enter>", self.__on_enter)
            self.canvas.tag_bind(self.tag, "<Leave>", self.__on_leave)
            self.canvas.tag_bind(self.tag, "<Button-1>", self.__on_click)
            self._bindings_done = True
        self.show("back")

    # -- appearance ----------------------------------------------------------

    def target_mode(self) -> str:
        """Return the mode that matches the card's real state."""
        state = self.card.card_state
        if state is CardState.MATCHED:
            return "matched"
        if state is CardState.REVEALED:
            return "face"
        return "back"

    def image_for(self, mode: str, width: int, hover: bool = False):
        """Return the PhotoImage for a mode at a given width."""
        width = max(2, int(width))
        if mode == "back":
            edge = Palette.CARD_HOVER_EDGE if hover else None
            return self.assets.card_back(width, self.height, edge)
        if mode == "matched":
            return self.assets.card_face(
                self.card.card_value,
                width,
                self.height,
                edge=Palette.CARD_MATCHED_EDGE,
                edge_width=self.theme.px(theme.CARD_MATCHED_BORDER_WIDTH),
            )
        return self.assets.card_face(self.card.card_value, width, self.height)

    def show(self, mode: str, hover: bool = False) -> None:
        """Draw a mode at full width."""
        self.mode = mode
        image = self.image_for(mode, self.width, hover)
        self._image_reference = image
        if not self._image_item:
            return
        self.canvas.itemconfigure(self._image_item, image=image)
        self.canvas.coords(self._image_item, self.x, self.y)

    def flip_to_face(self, steps: int = theme.FLIP_STEPS, frame_ms: int = theme.FLIP_FRAME_MS) -> None:
        """Animate the card turning over without blocking the event loop."""
        if self.mode != "back":
            self.show(self.target_mode())
            return
        target = self.target_mode()
        if target == "back":
            return
        for step in range(1, steps + 1):
            self.screen.schedule(
                step * frame_ms, lambda current=step: self.__flip_frame(current, steps, target)
            )

    def __flip_frame(self, step: int, steps: int, target: str) -> None:
        """Draw one frame of the flip."""
        if not self._image_item:
            return
        progress = step / steps
        factor = abs(math.cos(math.pi * progress))
        current_width = max(2, int(self.width * factor))
        mode = target if progress >= 0.5 else "back"
        image = self.image_for(mode, current_width)
        self._image_reference = image
        self.canvas.itemconfigure(self._image_item, image=image)
        offset = (self.width - current_width) / 2
        self.canvas.coords(self._image_item, int(self.x + offset), self.y)
        if step == steps:
            self.show(target)

    # -- pointer -------------------------------------------------------------

    def __on_enter(self, _event: tk.Event) -> None:
        """Highlight a hidden card."""
        if self.mode != "back":
            return
        self.show("back", hover=True)
        self.canvas.configure(cursor="hand2")

    def __on_leave(self, _event: tk.Event) -> None:
        """Remove the highlight."""
        self.canvas.configure(cursor="")
        if self.mode == "back":
            self.show("back", hover=False)

    def __on_click(self, _event: tk.Event) -> None:
        """Report the click to the screen."""
        self.screen.on_card_clicked(self.card_id)

    def destroy(self) -> None:
        """Remove the card from the canvas."""
        if self._image_item:
            self.canvas.delete(self.tag)
            self._image_item = 0


class GameplayScreen(BaseScreen):
    """Play one round and show its statistics."""

    background = "gameplay"

    def __init__(self, app) -> None:
        """Prepare the round state."""
        super().__init__(app)
        self.game: Game | None = None
        self.player = None
        self.difficulty = "easy"
        self._views: dict[int, CardView] = {}
        self._hud_items: dict[str, int] = {}
        self._timer_job: str | None = None
        self._mismatch_job: str | None = None
        self._mismatch_deadline: float | None = None
        self._result_saved = False
        self._finished = False
        self._pending_result = None
        self._control_buttons: list = []
        self.next_button = None

    # -- lifecycle -----------------------------------------------------------

    def on_show(self, player=None, difficulty: str = "easy") -> None:
        """Create the round that this screen will play."""
        if player is not None:
            self.player = player
            self.difficulty = difficulty
            self.game = Game(player, difficulty)
            self.app.audio.reset_streak()
            self._result_saved = False
            self._finished = False

    def on_hide(self) -> None:
        """Stop every scheduled callback before leaving the screen."""
        self._stop_timer_loop()
        self.cancel(self._mismatch_job)
        self._mismatch_job = None
        super().on_hide()

    # -- drawing -------------------------------------------------------------

    def render(self, width: int, height: int) -> None:
        """Draw the header, the board and the controls."""
        self.begin_render(width, height)
        self.draw_background()
        self._views = {}
        self._hud_items = {}
        # begin_render cancelled every callback, so the old handles are stale.
        self._timer_job = None
        self._mismatch_job = None
        self._control_buttons = []
        self.next_button = None

        if self.game is None:
            self.text(
                width // 2,
                height // 2,
                "Preparing the board...",
                self.theme.fonts.heading(theme.HEADING_SIZE),
                Palette.TEXT_MUTED,
            )
            return

        hud_bottom = self.__draw_header(width)
        controls_top = self.__draw_controls(width, height)
        self.__draw_board(width, hud_bottom, controls_top)
        self.refresh_hud()
        self.sync_views()
        self.__resume_pending_work()

    def __draw_header(self, width: int) -> float:
        """Draw the player, difficulty and live statistics, returning the bottom."""
        margin = self.theme.px(28)
        top = self.theme.px(18)
        panel_height = self.theme.px(94)
        panel_width = width - 2 * margin
        self.panel(margin, top, panel_width, panel_height)

        center_y = top + panel_height / 2
        name_x = margin + self.theme.px(26)
        self.text(
            name_x,
            center_y - self.theme.px(12),
            self.game.player.name,
            self.theme.fonts.heading(theme.SUBHEADING_SIZE),
            anchor="w",
        )
        self.text(
            name_x,
            center_y + self.theme.px(14),
            self.game.difficulty.title(),
            self.theme.fonts.body(theme.SMALL_SIZE),
            Palette.TEXT_MUTED,
            anchor="w",
        )

        fields = (
            ("Time", "time"),
            ("Attempts", "attempts"),
            ("Matched", "matched"),
            ("Remaining", "remaining"),
            ("Score", "score"),
        )
        fields_start = name_x + self.theme.px(230)
        fields_end = margin + panel_width - self.theme.px(26)
        field_width = max(1, (fields_end - fields_start) / len(fields))
        for index, (label, key) in enumerate(fields):
            center_x = fields_start + field_width * (index + 0.5)
            self.text(
                center_x,
                center_y - self.theme.px(16),
                label.upper(),
                self.theme.fonts.body(theme.HUD_LABEL_SIZE, "bold"),
                Palette.TEXT_DIM,
            )
            self._hud_items[key] = self.text(
                center_x,
                center_y + self.theme.px(12),
                "-",
                self.theme.fonts.heading(theme.HUD_VALUE_SIZE),
            )
        return top + panel_height

    def __draw_board(self, width: int, hud_bottom: float, controls_top: float) -> None:
        """Lay the cards out inside the free area and create their views."""
        board = self.game.board
        rows, columns = board.rows, board.columns
        gap = self.theme.px(theme.CARD_GAP)
        margin = self.theme.px(28)
        top = hud_bottom + self.theme.px(22)
        bottom = controls_top - self.theme.px(18)
        available_height = max(self.theme.px(160), bottom - top)
        available_width = min(self.theme.px(theme.BOARD_MAX_WIDTH), width - 2 * margin)

        card_width = (available_width - gap * (columns - 1)) / columns
        card_height = card_width / theme.CARD_ASPECT_RATIO
        if card_height * rows + gap * (rows - 1) > available_height:
            card_height = (available_height - gap * (rows - 1)) / rows
            card_width = card_height * theme.CARD_ASPECT_RATIO

        card_width = max(24, int(card_width))
        card_height = max(32, int(card_height))
        board_width = card_width * columns + gap * (columns - 1)
        board_height = card_height * rows + gap * (rows - 1)
        start_x = (width - board_width) / 2
        start_y = top + max(0, (available_height - board_height) / 2)

        cards = board.board
        for row_index, row in enumerate(cards):
            for column_index, card in enumerate(row):
                x = start_x + column_index * (card_width + gap)
                y = start_y + row_index * (card_height + gap)
                if card.card_id is None:
                    continue
                self._views[card.card_id] = CardView(
                    self, card, x, y, card_width, card_height
                )

    def __draw_controls(self, width: int, height: int) -> float:
        """Draw the buttons under the board, returning their top edge."""
        for button in self._control_buttons:
            button.destroy()
        self._control_buttons = []
        self.next_button = None

        button_height = self.theme.px(theme.SMALL_BUTTON_HEIGHT)
        small_width = self.theme.px(theme.SMALL_BUTTON_WIDTH)
        next_width = self.theme.px(220)
        gap = self.theme.px(16)
        y = height - button_height - self.theme.px(22)
        finished = self.game is not None and self.game.status is GameStatus.ENDED

        if finished:
            # The board is cleared: offer the way to the results in the middle.
            total = 2 * small_width + next_width + 2 * gap
            left = (width - total) / 2
            self._control_buttons.append(
                self.button(
                    left, y, small_width, button_height, "Restart", self.restart, "small", "restart"
                )
            )
            self.next_button = self.button(
                left + small_width + gap,
                y,
                next_width,
                button_height,
                "Next",
                self.__show_results,
                "accent",
                "play",
            )
            self._control_buttons.append(self.next_button)
            self._control_buttons.append(
                self.button(
                    left + small_width + next_width + 2 * gap,
                    y,
                    small_width,
                    button_height,
                    "Main Menu",
                    lambda: self.app.show_screen("main_menu"),
                    "small",
                    "home",
                )
            )
            return y

        total = 2 * small_width + gap
        left = (width - total) / 2
        self._control_buttons.append(
            self.button(
                left, y, small_width, button_height, "Restart", self.restart, "small", "restart"
            )
        )
        self._control_buttons.append(
            self.button(
                left + small_width + gap,
                y,
                small_width,
                button_height,
                "Main Menu",
                lambda: self.app.show_screen("main_menu"),
                "small",
                "home",
            )
        )
        return y

    # -- live values ---------------------------------------------------------

    def refresh_hud(self) -> None:
        """Copy the current statistics from the game onto the header."""
        if self.game is None or not self._hud_items:
            return
        statistics = self.game.statistics
        values = {
            "time": format_duration(statistics.elapsed_time),
            "attempts": str(statistics.attempts),
            "matched": f"{statistics.matched_pairs}/{statistics.total_pairs}",
            "remaining": str(statistics.remaining_pairs),
            "score": str(self.game.score),
        }
        for key, item in self._hud_items.items():
            try:
                self.canvas.itemconfigure(item, text=values.get(key, "-"))
            except tk.TclError:
                continue

    def sync_views(self, animated_id: int | None = None) -> None:
        """Match every card drawing to its real state."""
        for card_id, view in self._views.items():
            if card_id == animated_id:
                continue
            target = view.target_mode()
            if view.mode != target:
                view.show(target)

    # -- interaction ---------------------------------------------------------

    def on_card_clicked(self, card_id: int) -> None:
        """Send one selection to the game and draw the outcome."""
        if self.game is None or self._finished:
            return
        if self.game.status is GameStatus.ENDED:
            return

        result = self.game.select_card(card_id)
        if result in (
            SelectionResult.FIRST_CARD_SELECTED,
            SelectionResult.PAIR_MATCHED,
            SelectionResult.PAIR_MISMATCHED,
        ):
            self.__animate(card_id)
            self.__start_timer_loop()

        if result is SelectionResult.PAIR_MATCHED:
            if self.game.status is GameStatus.ENDED:
                # The match that clears the board gets the victory sound only.
                self.app.audio.register_victory()
                self.sync_views(animated_id=card_id)
                self.__finish_game()
            else:
                self.app.audio.register_match()
                self.sync_views(animated_id=card_id)
        elif result is SelectionResult.PAIR_MISMATCHED:
            self.app.audio.register_mismatch()
            self.__schedule_mismatch()
        elif result is SelectionResult.FIRST_CARD_SELECTED:
            self.sync_views(animated_id=card_id)

        self.refresh_hud()

    def __animate(self, card_id: int) -> None:
        """Flip the card that was just revealed."""
        view = self._views.get(card_id)
        if view is not None:
            view.flip_to_face()

    # -- mismatch handling ---------------------------------------------------

    def __schedule_mismatch(self) -> None:
        """Resolve the mismatch after the configured delay."""
        delay = config.MISMATCH_DELAY_MS
        self._mismatch_deadline = time.monotonic() + delay / 1000
        self.cancel(self._mismatch_job)
        self._mismatch_job = self.schedule(delay, self.resolve_mismatch)

    def resolve_mismatch(self) -> None:
        """Hide the waiting pair through the game's own method."""
        self._mismatch_job = None
        self._mismatch_deadline = None
        if self.game is None or self.game.status is not GameStatus.WAITING_TO_HIDE_CARDS:
            return
        try:
            self.game.resolve_mismatch()
        except RuntimeError:
            return
        self.sync_views()
        self.refresh_hud()

    def __resume_pending_work(self) -> None:
        """Restart the timer loop and any pending resolution after a redraw."""
        if self.game is None:
            return
        if self.game.status in (GameStatus.PLAYING, GameStatus.WAITING_TO_HIDE_CARDS):
            self.__start_timer_loop()
        if (
            self.game.status is GameStatus.WAITING_TO_HIDE_CARDS
            and self._mismatch_deadline is not None
            and self._mismatch_job is None
        ):
            remaining = max(0.0, self._mismatch_deadline - time.monotonic())
            self._mismatch_job = self.schedule(int(remaining * 1000), self.resolve_mismatch)

    # -- timer ---------------------------------------------------------------

    def __start_timer_loop(self) -> None:
        """Refresh the displayed time while the round is running."""
        if self._timer_job is not None or self.game is None:
            return
        if self.game.status not in (GameStatus.PLAYING, GameStatus.WAITING_TO_HIDE_CARDS):
            return
        self._timer_job = self.schedule(theme.TIMER_REFRESH_MS, self.__tick)

    def __tick(self) -> None:
        """Refresh once and queue the next refresh."""
        self._timer_job = None
        if self.game is None:
            return
        self.refresh_hud()
        if self.game.status in (GameStatus.PLAYING, GameStatus.WAITING_TO_HIDE_CARDS):
            self._timer_job = self.schedule(theme.TIMER_REFRESH_MS, self.__tick)

    def _stop_timer_loop(self) -> None:
        """Cancel the refresh loop."""
        self.cancel(self._timer_job)
        self._timer_job = None

    # -- round control -------------------------------------------------------

    def restart(self) -> None:
        """Throw the round away and deal a new board."""
        if self.game is None:
            return
        self._stop_timer_loop()
        self.cancel(self._mismatch_job)
        self._mismatch_job = None
        self._mismatch_deadline = None
        self._finished = False
        self._result_saved = False
        self._pending_result = None
        self.invalidate()
        self.game.restart()
        self.app.audio.reset_streak()
        self.render(self.width, self.height)

    def __finish_game(self) -> None:
        """Freeze the cleared board and wait for the player to move on."""
        self._finished = True
        self._stop_timer_loop()
        self.cancel(self._mismatch_job)
        self._mismatch_job = None
        self._mismatch_deadline = None
        try:
            result = self.game.get_result()
        except RuntimeError:
            return

        # Nothing is saved here: the round is recorded only when the results
        # screen is actually opened, so leaving from this board writes nothing.
        self._pending_result = result
        self.refresh_hud()
        self.__draw_controls(self.width, self.height)

    def __show_results(self) -> None:
        """Save the cleared round once and open the results screen."""
        result = self._pending_result
        if result is None:
            return
        saved = False
        if not self._result_saved:
            self._result_saved = True
            try:
                saved = bool(self.app.storage.save_result(result))
            except Exception:  # a broken results file must not end the game
                saved = False
        self._pending_result = None
        self.app.show_results(result, saved, self.player)
