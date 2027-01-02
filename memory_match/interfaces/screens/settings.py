"""Draw the settings screen: audio switches, volumes and fullscreen."""

from __future__ import annotations

from memory_match.interfaces import theme
from memory_match.interfaces.screens.base import BaseScreen
from memory_match.interfaces.screens.widgets import CanvasSlider, CanvasToggle
from memory_match.interfaces.theme import Palette


class SettingsScreen(BaseScreen):
    """Change the session settings and apply them immediately."""

    background = "main_menu"

    def __init__(self, app) -> None:
        """Prepare the setting state."""
        super().__init__(app)
        self._toggles: dict[str, CanvasToggle] = {}
        self._sliders: dict[str, CanvasSlider] = {}
        self._volume_items: dict[str, int] = {}

    # -- drawing -------------------------------------------------------------

    def render(self, width: int, height: int) -> None:
        """Draw the settings rows."""
        self.begin_render(width, height)
        self.draw_background()
        self._toggles = {}
        self._sliders = {}
        self._volume_items = {}

        panel_width = min(self.theme.px(820), int(width * 0.9))
        panel_height = min(self.theme.px(700), int(height * 0.92))
        panel_x = (width - panel_width) / 2
        panel_y = (height - panel_height) / 2
        self.panel(panel_x, panel_y, panel_width, panel_height)

        padding = self.theme.px(40)
        self.text(
            panel_x + padding,
            panel_y + self.theme.px(32),
            "Settings",
            self.theme.fonts.heading(theme.HEADING_SIZE),
            anchor="nw",
        )

        content_left = panel_x + padding
        content_width = panel_width - 2 * padding
        cursor = panel_y + self.theme.px(110)
        row_height = self.theme.px(78)

        cursor = self.__draw_toggle_row(
            content_left,
            cursor,
            content_width,
            row_height,
            "Music",
            "Plays outside a game",
            "music",
            self.app.audio.music_enabled,
            self.on_music_toggled,
        )
        cursor = self.__draw_toggle_row(
            content_left,
            cursor,
            content_width,
            row_height,
            "Sound effects",
            "Matches, mismatches and victories",
            "sound",
            self.app.audio.sound_enabled,
            self.on_sound_toggled,
        )
        cursor = self.__draw_slider_row(
            content_left,
            cursor,
            content_width,
            row_height,
            "Music volume",
            "music_volume",
            self.app.audio.music_volume,
            self.on_music_volume,
        )
        cursor = self.__draw_slider_row(
            content_left,
            cursor,
            content_width,
            row_height,
            "Effects volume",
            "effects_volume",
            self.app.audio.effects_volume,
            self.on_effects_volume,
        )
        cursor = self.__draw_toggle_row(
            content_left,
            cursor,
            content_width,
            row_height,
            "Fullscreen",
            "F11 or Esc also switches",
            "fullscreen",
            self.app.settings.get("fullscreen", True),
            self.on_fullscreen_toggled,
        )

        notice = self.app.audio.status_message
        if notice:
            self.text(
                content_left,
                cursor + self.theme.px(4),
                notice,
                self.theme.fonts.body(theme.SMALL_SIZE),
                Palette.DANGER,
                anchor="nw",
                width=int(content_width),
                justify="left",
            )

        back_width = self.theme.px(170)
        back_height = self.theme.px(theme.SMALL_BUTTON_HEIGHT)
        buttons_y = panel_y + panel_height - back_height - self.theme.px(30)
        if notice:
            retry_width = self.theme.px(180)
            gap = self.theme.px(16)
            total = back_width + gap + retry_width
            self.button(
                (width - total) / 2,
                buttons_y,
                back_width,
                back_height,
                "Back",
                lambda: self.app.show_screen("main_menu"),
                "small",
                "back",
            )
            self.button(
                (width - total) / 2 + back_width + gap,
                buttons_y,
                retry_width,
                back_height,
                "Retry audio",
                self.on_retry_audio,
                "small_primary",
            )
        else:
            self.button(
                (width - back_width) / 2,
                buttons_y,
                back_width,
                back_height,
                "Back",
                lambda: self.app.show_screen("main_menu"),
                "small",
                "back",
            )

    def __draw_toggle_row(
        self,
        left: float,
        top: float,
        width: float,
        height: float,
        label: str,
        hint: str,
        key: str,
        value: bool,
        handler,
    ) -> float:
        """Draw a labelled switch row and return the next row's top."""
        centre_y = top + height / 2
        self.text(left, centre_y - self.theme.px(11), label, self.theme.fonts.heading(theme.SUBHEADING_SIZE - 4), anchor="w")
        self.text(left, centre_y + self.theme.px(13), hint, self.theme.fonts.body(theme.SMALL_SIZE), Palette.TEXT_DIM, anchor="w")

        toggle_width = self.theme.px(74)
        toggle_height = self.theme.px(36)
        self._toggles[key] = CanvasToggle(
            self,
            left + width - toggle_width,
            centre_y - toggle_height / 2,
            toggle_width,
            toggle_height,
            value,
            handler,
        )
        return top + height

    def __draw_slider_row(
        self,
        left: float,
        top: float,
        width: float,
        height: float,
        label: str,
        key: str,
        value: float,
        handler,
    ) -> float:
        """Draw a labelled volume slider and return the next row's top."""
        centre_y = top + height / 2
        self.text(
            left,
            centre_y - self.theme.px(11),
            label,
            self.theme.fonts.heading(theme.SUBHEADING_SIZE - 4),
            anchor="w",
        )
        self._volume_items[key] = self.text(
            left + width,
            centre_y - self.theme.px(11),
            f"{int(round(value * 100))}%",
            self.theme.fonts.body(theme.SMALL_SIZE, "bold"),
            Palette.TEXT_MUTED,
            anchor="e",
        )

        slider_width = width * 0.62
        self._sliders[key] = CanvasSlider(
            self,
            left,
            centre_y + self.theme.px(8),
            slider_width,
            self.theme.px(26),
            value,
            handler,
        )
        return top + height

    # -- actions -------------------------------------------------------------

    def on_music_toggled(self, value: bool) -> None:
        """Switch the music on or off for the whole session."""
        self.app.set_music_enabled(value)

    def on_sound_toggled(self, value: bool) -> None:
        """Switch the sound effects on or off."""
        self.app.audio.set_sound_enabled(value)
        self.app.settings["sound"] = value

    def on_music_volume(self, value: float) -> None:
        """Apply a new music volume."""
        self.app.audio.set_music_volume(value)
        self.app.settings["music_volume"] = self.app.audio.music_volume
        self.__update_volume_label("music_volume", self.app.audio.music_volume)

    def on_effects_volume(self, value: float) -> None:
        """Apply a new effects volume."""
        self.app.audio.set_effects_volume(value)
        self.app.settings["effects_volume"] = self.app.audio.effects_volume
        self.__update_volume_label("effects_volume", self.app.audio.effects_volume)

    def on_fullscreen_toggled(self, value: bool) -> None:
        """Switch between fullscreen and a window."""
        self.app.set_fullscreen(value)

    def on_retry_audio(self) -> None:
        """Try to start the audio again and redraw with the new state."""
        self.app.retry_audio()
        self.render(self.width, self.height)

    def __update_volume_label(self, key: str, value: float) -> None:
        """Refresh the percentage shown next to a slider."""
        item = self._volume_items.get(key)
        if item:
            self.canvas.itemconfigure(item, text=f"{int(round(value * 100))}%")
