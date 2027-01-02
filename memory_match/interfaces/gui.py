"""Own the Tk root, the screens and the shared resources.

One root, one visible screen at a time. Screens are created when they are
shown and destroyed when they are left, so no scheduled callback can outlive
the screen that created it.
"""

from __future__ import annotations

import tkinter as tk

from memory_match.interfaces import theme
from memory_match.interfaces.asset_manager import AssetManager
from memory_match.interfaces.audio_manager import AudioManager
from memory_match.interfaces.screens.game_setup import GameSetupScreen
from memory_match.interfaces.screens.gameplay import GameplayScreen
from memory_match.interfaces.screens.how_to_play import HowToPlayScreen
from memory_match.interfaces.screens.leaderboard import LeaderboardScreen
from memory_match.interfaces.screens.main_menu import MainMenuScreen
from memory_match.interfaces.screens.results import ResultsScreen
from memory_match.interfaces.screens.settings import SettingsScreen
from memory_match.interfaces.theme import Palette
from memory_match.persistence.leaderboard import Leaderboard
from memory_match.persistence.storage import StorageManager


SCREEN_CLASSES = {
    "main_menu": MainMenuScreen,
    "game_setup": GameSetupScreen,
    "gameplay": GameplayScreen,
    "results": ResultsScreen,
    "leaderboard": LeaderboardScreen,
    "settings": SettingsScreen,
    "how_to_play": HowToPlayScreen,
}

WINDOW_TITLE = "Memory Match"
MINIMUM_WIDTH = 900
MINIMUM_HEIGHT = 600
DEFAULT_WINDOW_WIDTH = 1280
DEFAULT_WINDOW_HEIGHT = 820
ICON_RELATIVE_PATH = "images/icons/app.ico"


class MemoryMatchApp:
    """Run the game: hold the resources, switch screens, shut down cleanly."""

    def __init__(
        self,
        root: tk.Misc | None = None,
        storage: StorageManager | None = None,
        audio: AudioManager | None = None,
        assets: AssetManager | None = None,
        fullscreen: bool = True,
    ) -> None:
        """Prepare the window, the resources and the first screen."""
        theme.register_fonts()

        self._owns_root = root is None
        self.root = root or tk.Tk()
        self.storage = storage or StorageManager()
        self.leaderboard = Leaderboard(self.storage)
        self.assets = assets or AssetManager()
        self.audio = audio or AudioManager()
        self.settings = {
            "fullscreen": bool(fullscreen),
            "music": self.audio.music_enabled,
            "sound": self.audio.sound_enabled,
            "music_volume": self.audio.music_volume,
            "effects_volume": self.audio.effects_volume,
        }
        self.player = None
        self.current_screen = None
        self.current_screen_name = ""
        self._closed = False
        self.asset_problems = self.assets.validate_required_assets()

        self.__configure_root()
        self.__bind_keys()
        self.show_screen("main_menu")

    # -- window --------------------------------------------------------------

    def __configure_root(self) -> None:
        """Set the title, size, icon and close handler."""
        self.root.title(WINDOW_TITLE)
        self.root.configure(bg=Palette.INK)
        try:
            self.root.minsize(MINIMUM_WIDTH, MINIMUM_HEIGHT)
        except tk.TclError:  # pragma: no cover - depends on the window manager
            pass
        self.__apply_icon()
        try:
            self.root.protocol("WM_DELETE_WINDOW", self.close)
        except tk.TclError:  # pragma: no cover - depends on the window manager
            pass
        self.set_fullscreen(self.settings["fullscreen"])

    def __apply_icon(self) -> None:
        """Use the supplied icon where the platform accepts it."""
        icon_path = self.assets.path_for(ICON_RELATIVE_PATH)
        try:
            if icon_path.is_file():
                self.root.iconbitmap(default=str(icon_path))
        except tk.TclError:
            return

    def __bind_keys(self) -> None:
        """Bind the fullscreen shortcuts."""
        self.root.bind("<F11>", self.__on_toggle_fullscreen)
        self.root.bind("<Escape>", self.__on_escape)

    def __on_toggle_fullscreen(self, _event: tk.Event) -> str:
        """F11 switches between fullscreen and a window."""
        self.set_fullscreen(not self.settings.get("fullscreen", True))
        return "break"

    def __on_escape(self, _event: tk.Event) -> str | None:
        """Esc leaves fullscreen; it never closes the game by surprise."""
        if self.settings.get("fullscreen", True):
            self.set_fullscreen(False)
            return "break"
        return None

    def set_fullscreen(self, value: bool) -> None:
        """Switch the window mode and remember it for the session."""
        value = bool(value)
        self.settings["fullscreen"] = value
        try:
            self.root.attributes("-fullscreen", value)
        except tk.TclError:  # pragma: no cover - depends on the window manager
            return
        if value:
            self.__fill_screen()
        else:
            self.__centre_window()

    def __fill_screen(self) -> None:
        """Stretch the window over the whole display."""
        try:
            width = self.root.winfo_screenwidth()
            height = self.root.winfo_screenheight()
        except tk.TclError:  # pragma: no cover - depends on the window manager
            return
        try:
            self.root.geometry(f"{width}x{height}+0+0")
        except tk.TclError:  # pragma: no cover - depends on the window manager
            pass

    def __centre_window(self) -> None:
        """Place a windowed screen in the middle of the display."""
        try:
            screen_width = self.root.winfo_screenwidth()
            screen_height = self.root.winfo_screenheight()
        except tk.TclError:  # pragma: no cover - depends on the window manager
            return
        width = min(DEFAULT_WINDOW_WIDTH, max(MINIMUM_WIDTH, screen_width - 80))
        height = min(DEFAULT_WINDOW_HEIGHT, max(MINIMUM_HEIGHT, screen_height - 80))
        x = max(0, (screen_width - width) // 2)
        y = max(0, (screen_height - height) // 2)
        try:
            self.root.geometry(f"{width}x{height}+{x}+{y}")
        except tk.TclError:  # pragma: no cover - depends on the window manager
            pass

    # -- screens -------------------------------------------------------------

    def show_screen(self, name: str, **kwargs):
        """Destroy the current screen and show another one."""
        screen_class = SCREEN_CLASSES.get(name)
        if screen_class is None:
            raise KeyError(f"Unknown screen: {name}")
        if self._closed:
            return None

        if self.current_screen is not None:
            self.current_screen.on_hide()
            self.current_screen.destroy()
            self.current_screen = None

        screen = screen_class(self)
        self.current_screen = screen
        self.current_screen_name = name
        screen.pack(fill="both", expand=True)
        screen.on_show(**kwargs)
        self.__update_music()
        return screen

    def start_game(self, player, difficulty: str):
        """Open a new round for a validated player."""
        self.player = player
        return self.show_screen("gameplay", player=player, difficulty=difficulty)

    def show_results(self, result, saved: bool, player=None):
        """Open the results screen for a finished round."""
        if player is not None:
            self.player = player
        return self.show_screen("results", result=result, saved=saved, player=self.player)

    # -- audio ---------------------------------------------------------------

    def set_music_enabled(self, value: bool) -> None:
        """Switch the music and act on it straight away."""
        self.settings["music"] = bool(value)
        self.audio.set_music_enabled(bool(value))
        self.__update_music()

    def __update_music(self) -> None:
        """Play music everywhere except during a round."""
        if self.audio.music_enabled and self.current_screen_name != "gameplay":
            self.audio.play_music()
        else:
            self.audio.stop_music()

    # -- lifecycle -----------------------------------------------------------

    def run(self) -> None:
        """Hand control to Tk."""
        self.root.mainloop()

    def close(self) -> None:
        """Cancel pending work, release the audio and destroy the window."""
        if self._closed:
            return
        self._closed = True
        if self.current_screen is not None:
            try:
                self.current_screen.on_hide()
                self.current_screen.destroy()
            except tk.TclError:
                pass
            self.current_screen = None
        try:
            self.audio.shutdown()
        except Exception:  # pragma: no cover - audio must never block closing
            pass
        try:
            self.root.destroy()
        except tk.TclError:
            pass
