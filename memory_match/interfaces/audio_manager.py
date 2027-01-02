"""Play the menu music and the four sound effects through pygame.mixer.

Every failure is contained here: if the mixer or a file is unavailable the
game keeps running silently. The match streak lives in this module because it
only ever decides which effect to play.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

try:
    import pygame
except Exception:  # pragma: no cover - pygame is required, but never fatal
    pygame = None  # type: ignore[assignment]

from memory_match.interfaces import theme


MUSIC_DIRECTORY = theme.ASSETS_DIRECTORY / "sounds" / "music"
EFFECTS_DIRECTORY = theme.ASSETS_DIRECTORY / "sounds" / "effects"
MUSIC_FILE_NAME = "menu_theme.mp3"

# The four effects are identified by the number their file name starts with.
EFFECT_PREFIXES = {
    "first_match": "01",
    "mismatch": "02",
    "streak": "03",
    "victory": "04",
    "ready_prompt": "05",
    "ready_confirm": "06",
}

#: Effects the game can run without.  The setup confirmation is part of the
#: flow, but its two recordings may not be on disk yet, and a missing file
#: there should not be reported as a broken install.
OPTIONAL_EFFECTS = frozenset({"ready_prompt", "ready_confirm"})


class AudioManager:
    """Own the mixer, the music track, the effects and the match streak."""

    def __init__(
        self,
        music_directory: Path | None = None,
        effects_directory: Path | None = None,
        music_enabled: bool = True,
        sound_enabled: bool = True,
        music_volume: float = 0.45,
        effects_volume: float = 0.75,
    ) -> None:
        """Start the mixer if possible and locate the audio files."""
        self.music_directory = Path(music_directory or MUSIC_DIRECTORY)
        self.effects_directory = Path(effects_directory or EFFECTS_DIRECTORY)
        self._music_enabled = bool(music_enabled)
        self._sound_enabled = bool(sound_enabled)
        self._music_volume = self.__clamp(music_volume)
        self._effects_volume = self.__clamp(effects_volume)
        self._streak = 0
        self._available = False
        self._current_track: str | None = None
        self._music_path: Path | None = None
        self._effect_paths: dict[str, Path] = {}
        self._sounds: dict[str, object] = {}
        self.problems: list[str] = []
        self.failure_reason = ""

        self.__find_files()
        self.__start_mixer()

    # -- setup ---------------------------------------------------------------

    def __find_files(self) -> None:
        """Locate the music file and the four effects without failing."""
        candidate = self.music_directory / MUSIC_FILE_NAME
        self._music_path = candidate if candidate.is_file() else None
        if self._music_path is None:
            self.problems.append(f"Missing music file: {MUSIC_FILE_NAME}")

        for name, prefix in EFFECT_PREFIXES.items():
            matches = sorted(self.effects_directory.glob(f"{prefix}-*.mp3"))
            if not matches:
                matches = sorted(self.effects_directory.glob(f"{prefix}*.mp3"))
            if matches:
                self._effect_paths[name] = matches[0]
            elif name not in OPTIONAL_EFFECTS:
                self.problems.append(f"Missing sound effect starting with {prefix}")

    def __start_mixer(self) -> None:
        """Initialise pygame.mixer, remembering that it may not exist."""
        if pygame is None:
            self.__report_failure(
                "pygame is not installed in the Python that is running the game"
            )
            return
        try:
            pygame.mixer.init()
            pygame.mixer.music.set_volume(self._music_volume)
            self._available = True
            self.failure_reason = ""
        except Exception as error:  # pragma: no cover - depends on the machine
            self.__report_failure(f"could not start the audio mixer: {error}")

    def __report_failure(self, message: str) -> None:
        """Keep the reason, print it once and leave the game usable."""
        self._available = False
        self.failure_reason = message
        self.problems.append(message)
        print(f"[audio] {message}", file=sys.stderr)

    # -- state ---------------------------------------------------------------

    @property
    def available(self) -> bool:
        """Return whether the mixer is ready to play anything."""
        return self._available

    @property
    def music_enabled(self) -> bool:
        """Return whether menu music is switched on."""
        return self._music_enabled

    @property
    def sound_enabled(self) -> bool:
        """Return whether sound effects are switched on."""
        return self._sound_enabled

    @property
    def music_volume(self) -> float:
        """Return the music volume between 0 and 1."""
        return self._music_volume

    @property
    def effects_volume(self) -> float:
        """Return the effects volume between 0 and 1."""
        return self._effects_volume

    @property
    def streak(self) -> int:
        """Return the number of consecutive matches in this round."""
        return self._streak

    @property
    def status_message(self) -> str:
        """Return a short sentence for the screens, or an empty string."""
        if not self._available:
            reason = self.failure_reason or "no audio device was found"
            return f"Audio unavailable: {reason}"
        missing = [item for item in self.problems if item.startswith("Missing")]
        if missing:
            return f"{len(missing)} audio file(s) are missing."
        return ""

    def describe(self) -> str:
        """Return every recorded problem, one per line."""
        if not self.problems:
            return "Audio is ready."
        return "\n".join(self.problems)

    def retry(self) -> bool:
        """Try to start the audio again and report whether it worked."""
        if self._available:
            return True
        self.problems.clear()
        self.failure_reason = ""
        self._sounds.clear()
        self._current_track = None
        self.__find_files()
        self.__start_mixer()
        return self._available

    @staticmethod
    def __clamp(value: float) -> float:
        """Keep a volume inside 0..1."""
        try:
            number = float(value)
        except (TypeError, ValueError):
            return 0.0
        return max(0.0, min(1.0, number))

    # -- music ---------------------------------------------------------------

    def play_music(self) -> None:
        """Start the menu track unless it is already playing."""
        if not self._available or not self._music_enabled or self._music_path is None:
            return
        try:
            if self._current_track == MUSIC_FILE_NAME and pygame.mixer.music.get_busy():
                return
            pygame.mixer.music.load(str(self._music_path))
            pygame.mixer.music.set_volume(self._music_volume)
            pygame.mixer.music.play(loops=-1)
            self._current_track = MUSIC_FILE_NAME
        except Exception as error:  # pragma: no cover - depends on the machine
            self.problems.append(f"Could not play music: {error}")

    def stop_music(self) -> None:
        """Stop the music without forgetting which track it was."""
        if not self._available:
            return
        try:
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
        except Exception as error:  # pragma: no cover - depends on the machine
            self.problems.append(f"Could not stop music: {error}")

    def set_music_enabled(self, enabled: bool) -> None:
        """Switch the music on or off and act immediately."""
        self._music_enabled = bool(enabled)
        if not self._music_enabled:
            self.stop_music()

    # -- effects -------------------------------------------------------------

    def set_sound_enabled(self, enabled: bool) -> None:
        """Switch the sound effects on or off."""
        self._sound_enabled = bool(enabled)

    def set_music_volume(self, volume: float) -> None:
        """Apply a new music volume right away."""
        self._music_volume = self.__clamp(volume)
        if not self._available:
            return
        try:
            pygame.mixer.music.set_volume(self._music_volume)
        except Exception as error:  # pragma: no cover - depends on the machine
            self.problems.append(f"Could not change the music volume: {error}")

    def set_effects_volume(self, volume: float) -> None:
        """Apply a new effects volume to every loaded sound."""
        self._effects_volume = self.__clamp(volume)
        for sound in self._sounds.values():
            self.__apply_sound_volume(sound)

    def __apply_sound_volume(self, sound: object) -> None:
        """Set one sound's volume, ignoring mixer trouble."""
        try:
            sound.set_volume(self._effects_volume)  # type: ignore[attr-defined]
        except Exception:  # pragma: no cover - depends on the machine
            pass

    def __sound(self, name: str):
        """Load and cache one effect, returning None when it cannot play."""
        if name in self._sounds:
            return self._sounds[name]
        path = self._effect_paths.get(name)
        if path is None:
            return None
        try:
            sound = pygame.mixer.Sound(str(path))
        except Exception as error:  # pragma: no cover - depends on the machine
            self.problems.append(f"Could not load {path.name}: {error}")
            return None
        self.__apply_sound_volume(sound)
        self._sounds[name] = sound
        return sound

    def play_effect(self, name: str) -> bool:
        """Play one named effect, returning whether it started."""
        if not self._available or not self._sound_enabled:
            return False
        sound = self.__sound(name)
        if sound is None:
            return False
        try:
            sound.play()  # type: ignore[attr-defined]
        except Exception as error:  # pragma: no cover - depends on the machine
            self.problems.append(f"Could not play {name}: {error}")
            return False
        return True

    # -- match streak --------------------------------------------------------

    def register_match(self) -> int:
        """Count a match and play the matching effect."""
        self._streak += 1
        self.play_effect("streak" if self._streak >= 2 else "first_match")
        return self._streak

    def register_mismatch(self) -> None:
        """Reset the streak and play the mismatch effect."""
        self._streak = 0
        self.play_effect("mismatch")

    def register_victory(self) -> None:
        """Play the victory effect and end the streak."""
        self._streak = 0
        self.play_effect("victory")

    def reset_streak(self) -> None:
        """Forget the streak, for a restart or a new game."""
        self._streak = 0

    # -- teardown ------------------------------------------------------------

    def shutdown(self) -> None:
        """Stop the music and release the mixer."""
        if not self._available:
            return
        try:
            pygame.mixer.music.stop()
            pygame.mixer.quit()
        except Exception as error:  # pragma: no cover - depends on the machine
            self.problems.append(f"Could not shut the audio down: {error}")
        finally:
            self._available = False
            self._current_track = None
            self._sounds.clear()
