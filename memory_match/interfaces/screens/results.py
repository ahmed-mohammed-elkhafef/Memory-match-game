"""Draw the results of a finished round."""

from __future__ import annotations

from memory_match.core.game_result import GameResult
from memory_match.interfaces import theme
from memory_match.interfaces.formatting import format_duration
from memory_match.interfaces.screens.base import BaseScreen
from memory_match.interfaces.theme import Palette


class ResultsScreen(BaseScreen):
    """Show the finished game and offer the next step."""

    background = "main_menu"

    def __init__(self, app) -> None:
        """Prepare the result state."""
        super().__init__(app)
        self.result: GameResult | None = None
        self.player = None
        self.saved = False

    def on_show(self, result: GameResult | None = None, saved: bool = False, player=None) -> None:
        """Store the result that will be displayed."""
        self.result = result
        self.saved = saved
        self.player = player

    # -- drawing -------------------------------------------------------------

    def render(self, width: int, height: int) -> None:
        """Draw the result panel."""
        self.begin_render(width, height)
        self.draw_background()

        if self.result is None:
            self.text(
                width // 2,
                height // 2,
                "No result to show.",
                self.theme.fonts.heading(theme.HEADING_SIZE),
                Palette.TEXT_MUTED,
            )
            return

        panel_width = min(self.theme.px(700), int(width * 0.86))
        panel_height = min(self.theme.px(540), int(height * 0.92))
        panel_x = (width - panel_width) / 2
        panel_y = (height - panel_height) / 2
        self.panel(panel_x, panel_y, panel_width, panel_height)

        cursor = panel_y + self.theme.px(38)
        self.text(
            width // 2,
            cursor,
            "Board cleared!",
            self.theme.fonts.heading(theme.HEADING_SIZE + 6),
            Palette.ACCENT,
            anchor="n",
        )
        cursor += self.theme.px(66)

        self.text(
            width // 2,
            cursor,
            f"{self.result.player_name}  -  {self.result.difficulty.title()}",
            self.theme.fonts.body(theme.SUBHEADING_SIZE),
            Palette.TEXT_MUTED,
            anchor="n",
        )
        cursor += self.theme.px(52)

        self.text(
            width // 2,
            cursor,
            str(self.result.score),
            self.theme.fonts.heading(theme.RESULT_VALUE_SIZE + 16),
            Palette.TEXT,
            anchor="n",
        )
        self.text(
            width // 2,
            cursor + self.theme.px(66),
            "POINTS",
            self.theme.fonts.body(theme.SMALL_SIZE, "bold"),
            Palette.TEXT_DIM,
            anchor="n",
        )
        cursor += self.theme.px(110)

        stats = (
            ("Attempts", str(self.result.attempts)),
            ("Time", format_duration(self.result.elapsed_time)),
            ("Difficulty", self.result.difficulty.title()),
        )
        stats_width = panel_width - 2 * self.theme.px(56)
        column_width = stats_width / len(stats)
        for index, (label, value) in enumerate(stats):
            center_x = panel_x + self.theme.px(56) + column_width * (index + 0.5)
            self.text(
                center_x,
                cursor,
                label.upper(),
                self.theme.fonts.body(theme.HUD_LABEL_SIZE, "bold"),
                Palette.TEXT_DIM,
            )
            self.text(
                center_x,
                cursor + self.theme.px(26),
                value,
                self.theme.fonts.heading(theme.SUBHEADING_SIZE),
            )
        cursor += self.theme.px(74)

        message = (
            "Saved to the leaderboard."
            if self.saved
            else "This result could not be saved."
        )
        colour = Palette.SUCCESS if self.saved else Palette.DANGER
        self.text(
            width // 2,
            cursor,
            message,
            self.theme.fonts.body(theme.SMALL_SIZE),
            colour,
            anchor="n",
        )

        button_width = self.theme.px(210)
        button_height = self.theme.px(theme.SMALL_BUTTON_HEIGHT)
        gap = self.theme.px(16)
        total = 3 * button_width + 2 * gap
        buttons_y = panel_y + panel_height - button_height - self.theme.px(34)
        start_x = (width - total) / 2
        self.button(
            start_x,
            buttons_y,
            button_width,
            button_height,
            "Play Again",
            self.play_again,
            "primary",
            "restart",
        )
        self.button(
            start_x + button_width + gap,
            buttons_y,
            button_width,
            button_height,
            "Leaderboard",
            lambda: self.app.show_screen("leaderboard", difficulty=self.result.difficulty),
            "ghost",
            "trophy",
        )
        self.button(
            start_x + 2 * (button_width + gap),
            buttons_y,
            button_width,
            button_height,
            "Main Menu",
            lambda: self.app.show_screen("main_menu"),
            "ghost",
            "home",
        )

    # -- actions -------------------------------------------------------------

    def play_again(self) -> None:
        """Start a fresh round with the same player and difficulty."""
        if self.result is None:
            return
        player = self.player
        if player is None:
            return
        self.app.start_game(player, self.result.difficulty)
