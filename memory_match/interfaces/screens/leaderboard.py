"""Draw the per-difficulty leaderboard."""

from __future__ import annotations

from memory_match.interfaces import theme
from memory_match.interfaces.formatting import format_duration
from memory_match.interfaces.screens.base import BaseScreen
from memory_match.interfaces.screens.widgets import ScrollList
from memory_match.interfaces.theme import Palette


DIFFICULTY_ORDER = ("easy", "medium", "hard")


class LeaderboardScreen(BaseScreen):
    """Show the ranked results of one difficulty."""

    background = "main_menu"

    def __init__(self, app) -> None:
        """Prepare the filter state."""
        super().__init__(app)
        self.difficulty = "easy"
        self._list: ScrollList | None = None
        self._tab_buttons: list = []

    def on_show(self, difficulty: str = "easy") -> None:
        """Use the requested difficulty, ignoring unknown values."""
        if isinstance(difficulty, str) and difficulty.lower() in DIFFICULTY_ORDER:
            self.difficulty = difficulty.lower()
        else:
            self.difficulty = "easy"

    # -- drawing -------------------------------------------------------------

    def render(self, width: int, height: int) -> None:
        """Draw the tabs, the column titles and the rows."""
        self.begin_render(width, height)
        self.draw_background()
        self._list = None
        self._tab_buttons = []

        panel_width = min(self.theme.px(980), int(width * 0.9))
        panel_height = min(self.theme.px(720), int(height * 0.9))
        panel_x = (width - panel_width) / 2
        panel_y = (height - panel_height) / 2
        self.panel(panel_x, panel_y, panel_width, panel_height)

        padding = self.theme.px(34)
        self.text(
            panel_x + padding,
            panel_y + self.theme.px(30),
            "Leaderboard",
            self.theme.fonts.heading(theme.HEADING_SIZE),
            anchor="nw",
        )

        tab_width = self.theme.px(130)
        tab_height = self.theme.px(44)
        tab_gap = self.theme.px(12)
        tabs_x = panel_x + panel_width - padding - 3 * tab_width - 2 * tab_gap
        tabs_y = panel_y + self.theme.px(32)
        for index, name in enumerate(DIFFICULTY_ORDER):
            self._tab_buttons.append(
                self.button(
                    tabs_x + index * (tab_width + tab_gap),
                    tabs_y,
                    tab_width,
                    tab_height,
                    name.title(),
                    lambda key=name: self.select_difficulty(key),
                    "small_primary" if name == self.difficulty else "link",
                )
            )

        header_y = panel_y + self.theme.px(104)
        list_top = header_y + self.theme.px(30)
        list_height = panel_y + panel_height - padding - self.theme.px(96) - list_top
        list_width = panel_width - 2 * padding - self.theme.px(18)

        # The list draws on its own canvas, so columns are local to it and the
        # column titles are shifted by the list's left edge.
        list_left = panel_x + padding
        columns = self.__column_positions(0, list_width)
        for label, x, anchor in (
            ("RANK", columns[0], "w"),
            ("PLAYER", columns[1], "w"),
            ("ATTEMPTS", columns[2], "e"),
            ("TIME", columns[3], "e"),
            ("SCORE", columns[4], "e"),
        ):
            self.text(
                list_left + x,
                header_y,
                label,
                self.theme.fonts.body(theme.HUD_LABEL_SIZE, "bold"),
                Palette.TEXT_DIM,
                anchor=anchor,
            )

        self._list = ScrollList(
            self,
            list_left,
            list_top,
            list_width,
            list_height,
            background=Palette.PANEL,
        )
        self.__fill_list(columns, list_height)

        back_width = self.theme.px(160)
        back_height = self.theme.px(theme.SMALL_BUTTON_HEIGHT)
        self.button(
            (width - back_width) / 2,
            panel_y + panel_height - back_height - self.theme.px(30),
            back_width,
            back_height,
            "Back",
            lambda: self.app.show_screen("main_menu"),
            "small",
            "back",
        )

    def __column_positions(self, left: float, width: float) -> tuple[float, float, float, float, float]:
        """Return the x positions of the five columns."""
        return (
            left + self.theme.px(10),
            left + width * 0.16,
            left + width * 0.58,
            left + width * 0.76,
            left + width * 0.97,
        )

    def __fill_list(self, columns: tuple[float, ...], list_height: float) -> None:
        """Draw the ranking rows, or the empty message."""
        if self._list is None:
            return
        self._list.clear()
        rankings = self.app.leaderboard.get_rankings(self.difficulty)

        if not rankings:
            self._list.text(
                columns[1] - self.theme.px(10),
                list_height / 2,
                f"No {self.difficulty} games recorded yet.",
                self.theme.fonts.body(theme.BODY_SIZE),
                Palette.TEXT_MUTED,
                anchor="w",
            )
            self._list.text(
                columns[1] - self.theme.px(10),
                list_height / 2 + self.theme.px(26),
                "Finish a round to appear here.",
                self.theme.fonts.body(theme.SMALL_SIZE),
                Palette.TEXT_DIM,
                anchor="w",
            )
            self._list.finish(list_height)
            return

        row_height = self.theme.px(theme.ROW_HEIGHT)
        gap = self.theme.px(8)
        y = 0.0
        for index, (rank, result) in enumerate(rankings):
            fill = Palette.PANEL_LIGHT if index % 2 == 0 else Palette.INK_SOFT
            top, bottom = self._list.add_row(
                y, row_height, fill, self.theme.px(theme.ROW_RADIUS)
            )
            centre = (top + bottom) / 2
            font = self.theme.fonts.body(theme.BODY_SIZE)
            rank_font = self.theme.fonts.heading(theme.BODY_SIZE + 1)
            highlight = Palette.ACCENT if rank == 1 else Palette.TEXT
            self._list.text(columns[0], centre, str(rank), rank_font, highlight)
            self._list.text(columns[1], centre, result.player_name, font, Palette.TEXT)
            self._list.text(columns[2], centre, str(result.attempts), font, Palette.TEXT_MUTED, "e")
            self._list.text(
                columns[3], centre, format_duration(result.elapsed_time), font, Palette.TEXT_MUTED, "e"
            )
            self._list.text(columns[4], centre, str(result.score), rank_font, highlight, "e")
            y += row_height + gap

        self._list.finish(y)

    # -- actions -------------------------------------------------------------

    def select_difficulty(self, name: str) -> None:
        """Switch the filter and reload the rows."""
        if name == self.difficulty:
            return
        self.difficulty = name
        self.render(self.width, self.height)
