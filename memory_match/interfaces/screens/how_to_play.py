"""Explain the rules that the code actually implements."""

from __future__ import annotations

from memory_match import config
from memory_match.interfaces import theme
from memory_match.interfaces.screens.base import BaseScreen
from memory_match.interfaces.theme import Palette


class HowToPlayScreen(BaseScreen):
    """Describe a round, the scoring and the ranking."""

    background = "main_menu"

    # -- content -------------------------------------------------------------

    def __sections(self) -> list[tuple[str, str]]:
        """Build the rule text from the configuration the game reads."""
        delay = config.MISMATCH_DELAY_MS / 1000
        delay_text = f"{delay:.1f}".rstrip("0").rstrip(".")

        scores = ", ".join(
            f"{name.title()} {settings['initial_score']}"
            for name, settings in config.DIFFICULTY_SETTINGS.items()
        )
        time_bands = ", ".join(
            f"{threshold}s: -{percent}%"
            for threshold, percent in sorted(config.TIME_PENALTIES.items())
        )
        attempt_bands = ", ".join(
            f"{threshold}+: -{percent}%"
            for threshold, percent in sorted(config.ATTEMPT_PENALTIES.items())
        )
        sizes = "; ".join(
            f"{name.title()} {settings['rows']}x{settings['columns']}"
            f" ({settings['rows'] * settings['columns'] // 2} pairs)"
            for name, settings in config.DIFFICULTY_SETTINGS.items()
        )

        return [
            (
                "Clearing the board",
                "Click a card to reveal it. Click a second card to compare. "
                "Two cards with the same character stay face up. Two different "
                f"cards stay visible for {delay_text} seconds, then turn back over.",
            ),
            (
                "Attempts and the timer",
                "An attempt is counted only when two cards are compared. "
                "The timer starts with your first card and stops when the last "
                "pair is matched. Elapsed time is shown as MM:SS.",
            ),
            (
                "How the score works",
                f"Each difficulty starts from its own score: {scores}. "
                f"Time bands: {time_bands}. Extra attempts: {attempt_bands}. "
                "Only the highest band reached in each table is deducted, and the "
                "score never drops below zero.",
            ),
            (
                "Three difficulties",
                f"The board sizes come from the settings: {sizes}. A larger board "
                "starts from a higher score, but there are more pairs to remember.",
            ),
            (
                "The leaderboard",
                "Results are ranked separately for each difficulty: the highest "
                "score first, then the shortest time, then the fewest attempts. "
                "Equal results share a rank, so two players tied for first are "
                "followed by third place, and tied names are listed alphabetically.",
            ),
        ]

    # -- drawing -------------------------------------------------------------

    def render(self, width: int, height: int) -> None:
        """Draw the rules in two columns."""
        self.begin_render(width, height)
        self.draw_background()

        panel_width = min(self.theme.px(1080), int(width * 0.94))
        panel_height = min(self.theme.px(760), int(height * 0.94))
        panel_x = (width - panel_width) / 2
        panel_y = (height - panel_height) / 2
        self.panel(panel_x, panel_y, panel_width, panel_height)

        padding = self.theme.px(34)
        self.text(
            panel_x + padding,
            panel_y + self.theme.px(28),
            "How to Play",
            self.theme.fonts.heading(theme.HEADING_SIZE),
            anchor="nw",
        )

        sections = self.__sections()
        content_top = panel_y + self.theme.px(96)
        content_height = panel_y + panel_height - padding - self.theme.px(84) - content_top
        content_width = panel_width - 2 * padding
        gap = self.theme.px(20)
        column_width = (content_width - gap) / 2

        left_sections = sections[:3]
        right_sections = sections[3:]
        # Both columns share one card height so the page looks even.
        tallest = max(len(left_sections), len(right_sections))
        card_height = (content_height - gap * (tallest - 1)) / tallest
        self.__draw_column(
            panel_x + padding,
            content_top,
            column_width,
            content_height,
            left_sections,
            gap,
            card_height,
        )
        self.__draw_column(
            panel_x + padding + column_width + gap,
            content_top,
            column_width,
            content_height,
            right_sections,
            gap,
            card_height,
        )

        back_width = self.theme.px(160)
        back_height = self.theme.px(theme.SMALL_BUTTON_HEIGHT)
        self.button(
            (width - back_width) / 2,
            panel_y + panel_height - back_height - self.theme.px(26),
            back_width,
            back_height,
            "Back",
            lambda: self.app.show_screen("main_menu"),
            "small",
            "back",
        )

    def __draw_column(
        self,
        left: float,
        top: float,
        width: float,
        height: float,
        sections: list[tuple[str, str]],
        gap: float,
        card_height: float,
    ) -> None:
        """Draw one column of rule cards, centred vertically."""
        if not sections:
            return
        used = len(sections) * card_height + gap * (len(sections) - 1)
        column_top = top + max(0.0, (height - used) / 2)
        for index, (title, body) in enumerate(sections):
            card_top = column_top + index * (card_height + gap)
            self.panel(
                left,
                card_top,
                width,
                card_height,
                radius=18,
                fill=Palette.PANEL_LIGHT,
                border=Palette.PANEL_BORDER,
                border_width=1,
                shadow=False,
            )
            padding = self.theme.px(18)
            self.text(
                left + padding,
                card_top + padding,
                title,
                self.theme.fonts.heading(theme.BODY_SIZE + 3),
                Palette.ACCENT,
                anchor="nw",
            )
            self.text(
                left + padding,
                card_top + padding + self.theme.px(30),
                body,
                self.theme.fonts.body(theme.SMALL_SIZE),
                Palette.TEXT,
                anchor="nw",
                width=int(width - 2 * padding),
                justify="left",
            )
