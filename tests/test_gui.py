"""Exercise the GUI wiring: navigation, a full round, restart and audio.

These tests need a display. They are skipped automatically when Tk cannot
open a window, so the suite still runs on a headless machine.
"""

import time
import tkinter as tk
from pathlib import Path

import pytest

from memory_match import config
from memory_match.core.game_result import GameResult
from memory_match.core.player import Player
from memory_match.enums import CardState, GameStatus
from memory_match.interfaces import theme
from memory_match.interfaces.asset_manager import AssetManager
from memory_match.interfaces.audio_manager import AudioManager
from memory_match.interfaces.formatting import format_duration
from memory_match.persistence import storage as storage_module
from memory_match.persistence.storage import StorageManager


def require_display() -> None:
    """Skip the calling test when Tk cannot open a window."""
    try:
        probe = tk.Tk()
    except tk.TclError:
        pytest.skip("Tk is not available in this environment")
    probe.destroy()


def pump(app, milliseconds: int = 260) -> None:
    """Process Tk events for a while without sleeping the whole time."""
    end = time.monotonic() + milliseconds / 1000
    while time.monotonic() < end:
        app.root.update()
        time.sleep(0.002)


def hidden_pairs(game) -> list[tuple[int, int]]:
    """Group the still hidden cards by value."""
    groups: dict[str, list[int]] = {}
    for row in game.board.board:
        for card in row:
            if card.card_state is CardState.HIDDEN:
                groups.setdefault(card.card_value, []).append(card.card_id)
    return [tuple(ids) for ids in groups.values()]


@pytest.fixture
def results_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point storage at a temporary file before anything reads it."""
    path = tmp_path / "results.json"
    monkeypatch.setattr(storage_module, "RESULTS_FILE_PATH", path)
    return path


@pytest.fixture
def app(results_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Create the application against a temporary results file."""
    pytest.importorskip("PIL")
    require_display()

    from memory_match.interfaces.gui import MemoryMatchApp

    application = MemoryMatchApp(fullscreen=False)
    pump(application, 300)
    yield application
    application.close()


def test_every_screen_opens(app) -> None:
    """Open each screen and check it became the current one."""
    for name in (
        "game_setup",
        "leaderboard",
        "settings",
        "how_to_play",
        "main_menu",
    ):
        app.show_screen(name)
        pump(app, 250)
        assert app.current_screen_name == name
        assert app.current_screen.winfo_exists()


def test_importing_gui_modules_has_no_side_effects() -> None:
    """Import the interface modules without starting Tk."""
    import importlib

    for module in (
        "memory_match.interfaces.theme",
        "memory_match.interfaces.asset_manager",
        "memory_match.interfaces.audio_manager",
        "memory_match.interfaces.gui",
        "memory_match.interfaces.screens",
        "memory_match.interfaces.screens.main_menu",
        "memory_match.interfaces.screens.game_setup",
        "memory_match.interfaces.screens.gameplay",
        "memory_match.interfaces.screens.results",
        "memory_match.interfaces.screens.leaderboard",
        "memory_match.interfaces.screens.settings",
        "memory_match.interfaces.screens.how_to_play",
    ):
        assert importlib.import_module(module) is not None


def test_setup_rejects_an_invalid_name_and_uses_player(app) -> None:
    """Show Player's own validation message instead of crashing."""
    app.show_screen("game_setup")
    pump(app, 250)
    screen = app.current_screen
    screen._entry.delete(0, "end")
    screen._entry.insert(0, "A1")
    screen.start_game()
    pump(app, 100)

    assert app.current_screen_name == "game_setup"
    assert "English letters" in screen.canvas.itemcget(screen._error_item, "text")


def test_setup_generates_an_anonymous_name(app) -> None:
    """Leave the field empty and let Player name the player."""
    app.show_screen("game_setup")
    pump(app, 250)
    screen = app.current_screen
    screen._entry.delete(0, "end")
    screen.start_game()
    pump(app, 200)
    screen.confirm_start()
    pump(app, 400)

    assert app.current_screen_name == "gameplay"
    assert app.current_screen.game.player.name.startswith("Anonymous")


def test_start_asks_before_dealing_the_board(app, monkeypatch: pytest.MonkeyPatch) -> None:
    """Start opens a question, plays the prompt effect and only then deals."""
    played: list[str] = []
    monkeypatch.setattr(app.audio, "play_effect", lambda name: played.append(name) or True)

    app.show_screen("game_setup")
    pump(app, 250)
    screen = app.current_screen
    screen._entry.delete(0, "end")
    screen._entry.insert(0, "Ahmed")
    screen.start_game()
    pump(app, 100)

    assert app.current_screen_name == "game_setup"
    assert screen._confirming is True
    assert screen._entry.cget("state") == "disabled"
    assert played == ["ready_prompt"]

    # A second press must not stack another question or replay the prompt.
    screen.start_game()
    pump(app, 50)
    assert played == ["ready_prompt"]

    screen.confirm_start()
    pump(app, 400)
    assert app.current_screen_name == "gameplay"
    assert played == ["ready_prompt", "ready_confirm"]
    assert app.current_screen.game.player.name == "Ahmed"


def test_cancelling_the_confirmation_keeps_the_setup_state(
    app, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Cancel leaves the name, the difficulty and the effects untouched."""
    played: list[str] = []
    monkeypatch.setattr(app.audio, "play_effect", lambda name: played.append(name) or True)

    app.show_screen("game_setup")
    pump(app, 250)
    screen = app.current_screen
    screen.select_difficulty("hard")
    pump(app, 100)
    screen._entry.delete(0, "end")
    screen._entry.insert(0, "Mona")
    screen.start_game()
    pump(app, 100)
    assert screen._confirming is True

    screen.cancel_confirmation()
    pump(app, 100)

    assert app.current_screen_name == "game_setup"
    assert screen._confirming is False
    assert screen._entry.get() == "Mona"
    assert screen._entry.cget("state") == "normal"
    assert screen.difficulty == "hard"
    assert played == ["ready_prompt"]

    # The question can be opened again after a cancel.
    screen.start_game()
    pump(app, 100)
    assert screen._confirming is True
    assert played == ["ready_prompt", "ready_prompt"]


def test_finished_board_is_held_until_next(app, results_path: Path) -> None:
    """The cleared board stays on screen, unsaved, until Next is pressed."""
    app.start_game(Player("Ahmed"), "easy")
    pump(app, 400)
    screen = app.current_screen
    game = screen.game
    pairs = hidden_pairs(game)
    assert screen.next_button is None

    for index, (first, second) in enumerate(pairs):
        screen.on_card_clicked(first)
        pump(app, 30)
        screen.on_card_clicked(second)
        pump(app, 30)
        if index < len(pairs) - 1:
            assert screen.next_button is None

    pump(app, 500)
    assert game.status is GameStatus.ENDED
    assert app.current_screen_name == "gameplay"
    assert screen.next_button is not None
    assert all(
        card.card_state is CardState.MATCHED
        for row in game.board.board
        for card in row
    )
    assert StorageManager().load_results() == []

    frozen_time = screen.canvas.itemcget(screen._hud_items["time"], "text")
    frozen_score = screen.canvas.itemcget(screen._hud_items["score"], "text")
    pump(app, 1200)
    assert screen.canvas.itemcget(screen._hud_items["time"], "text") == frozen_time
    assert screen.canvas.itemcget(screen._hud_items["score"], "text") == frozen_score

    screen.next_button.invoke()
    pump(app, 400)
    assert app.current_screen_name == "results"
    records = StorageManager().load_results()
    assert len(records) == 1
    assert records[0] == game.get_result()
    assert records[0].difficulty == "easy"


def test_leaving_the_finished_board_saves_nothing(app, results_path: Path) -> None:
    """Main Menu and Restart from the cleared board must not record the round."""

    def play_to_the_end(player_name: str):
        """Play every pair and return the screen showing the cleared board."""
        app.start_game(Player(player_name), "easy")
        pump(app, 300)
        screen = app.current_screen
        for first, second in hidden_pairs(screen.game):
            screen.on_card_clicked(first)
            pump(app, 20)
            screen.on_card_clicked(second)
            pump(app, 20)
        pump(app, 300)
        assert screen.game.status is GameStatus.ENDED
        assert screen.next_button is not None
        return screen

    play_to_the_end("Mona")
    app.show_screen("main_menu")
    pump(app, 300)
    assert StorageManager().load_results() == []

    screen = play_to_the_end("Omar")
    screen.restart()
    pump(app, 300)
    assert StorageManager().load_results() == []
    assert screen.game.status is GameStatus.READY
    assert screen.next_button is None


def test_final_match_plays_only_the_victory_sound(app, monkeypatch: pytest.MonkeyPatch) -> None:
    """The clearing match must not also fire the match or the streak effect."""
    played: list[str] = []
    monkeypatch.setattr(app.audio, "register_match", lambda: played.append("match"))
    monkeypatch.setattr(app.audio, "register_mismatch", lambda: played.append("mismatch"))
    monkeypatch.setattr(app.audio, "register_victory", lambda: played.append("victory"))

    app.start_game(Player("Sara"), "easy")
    pump(app, 300)
    screen = app.current_screen
    pairs = hidden_pairs(screen.game)
    for first, second in pairs:
        screen.on_card_clicked(first)
        pump(app, 20)
        screen.on_card_clicked(second)
        pump(app, 20)

    assert played == ["match"] * (len(pairs) - 1) + ["victory"]

    app.root.geometry("1100x760")
    pump(app, 500)
    assert played.count("victory") == 1
    assert screen.next_button is not None


def test_abandoned_game_is_never_saved(app, results_path: Path) -> None:
    """Leaving in the middle must not write a result."""
    app.start_game(Player("Mona"), "easy")
    pump(app, 400)
    screen = app.current_screen
    first, second = hidden_pairs(screen.game)[0]
    screen.on_card_clicked(first)
    pump(app, 50)
    screen.on_card_clicked(second)
    pump(app, 50)

    app.show_screen("main_menu")
    pump(app, 300)

    assert StorageManager().load_results() == []


def test_restart_during_pending_mismatch_is_safe(app) -> None:
    """A stale resolution callback must not touch the new round."""
    app.start_game(Player("Omar"), "easy")
    pump(app, 400)
    screen = app.current_screen
    game = screen.game
    pairs = hidden_pairs(game)
    screen.on_card_clicked(pairs[0][0])
    pump(app, 40)
    screen.on_card_clicked(pairs[1][0])
    pump(app, 60)
    assert game.status is GameStatus.WAITING_TO_HIDE_CARDS

    screen.restart()
    pump(app, config.MISMATCH_DELAY_MS + 400)

    assert game.status is GameStatus.READY
    assert game.statistics.attempts == 0
    assert screen._after_ids == set()
    assert all(
        card.card_state is CardState.HIDDEN
        for row in game.board.board
        for card in row
    )


def test_leaving_gameplay_cancels_pending_callbacks(app) -> None:
    """Switching screens must leave no scheduled work behind."""
    app.start_game(Player("Sara"), "medium")
    pump(app, 400)
    screen = app.current_screen
    pairs = hidden_pairs(screen.game)
    screen.on_card_clicked(pairs[0][0])
    pump(app, 40)
    screen.on_card_clicked(pairs[1][0])
    pump(app, 60)
    assert screen._after_ids

    app.show_screen("main_menu")
    pump(app, config.MISMATCH_DELAY_MS + 300)

    assert app.current_screen_name == "main_menu"


def test_resize_keeps_the_pending_mismatch_alive(app) -> None:
    """A resize cancels callbacks, so the resolution must be rescheduled."""
    app.start_game(Player("Dina"), "easy")
    pump(app, 400)
    screen = app.current_screen
    game = screen.game
    pairs = hidden_pairs(game)
    screen.on_card_clicked(pairs[0][0])
    pump(app, 40)
    screen.on_card_clicked(pairs[1][0])
    pump(app, 60)
    assert game.status is GameStatus.WAITING_TO_HIDE_CARDS

    app.root.geometry("1000x700")
    pump(app, 400)
    pump(app, config.MISMATCH_DELAY_MS + 500)

    assert game.status is GameStatus.PLAYING
    assert screen._mismatch_job is None


def test_timer_is_refreshed_from_the_game(app) -> None:
    """The header shows the elapsed time the game itself measures."""
    app.start_game(Player("Kareem"), "easy")
    pump(app, 400)
    screen = app.current_screen
    pairs = hidden_pairs(screen.game)
    screen.on_card_clicked(pairs[0][0])
    pump(app, 1250)

    shown = screen.canvas.itemcget(screen._hud_items["time"], "text")
    assert shown == format_duration(screen.game.statistics.elapsed_time)
    assert shown != "00:00"


def test_leaderboard_filters_by_difficulty(app, results_path: Path) -> None:
    """Seed two difficulties and check the rows that are drawn."""
    manager = StorageManager()
    manager.save_result(GameResult("Ahmed", "easy", 6, 40, 1000))
    manager.save_result(GameResult("Gamal", "easy", 7, 50, 950))
    manager.save_result(GameResult("Mona", "medium", 8, 45, 1500))

    app.show_screen("leaderboard", difficulty="easy")
    pump(app, 400)
    screen = app.current_screen
    easy_rows = texts(screen)
    assert "Ahmed" in easy_rows and "Gamal" in easy_rows
    assert "Mona" not in easy_rows

    screen.select_difficulty("medium")
    pump(app, 400)
    medium_rows = texts(screen)
    assert "Mona" in medium_rows
    assert "Ahmed" not in medium_rows

    screen.select_difficulty("hard")
    pump(app, 400)
    assert any("No hard games" in text for text in texts(screen))


def texts(screen) -> list[str]:
    """Collect the strings drawn inside a leaderboard list."""
    canvas = screen._list.canvas
    collected = []
    for item in canvas.find_all():
        if canvas.type(item) == "text":
            collected.append(canvas.itemcget(item, "text"))
    return collected


def test_settings_toggle_audio_and_fullscreen(app) -> None:
    """Every control must reach the audio manager immediately."""
    app.show_screen("settings")
    pump(app, 300)
    screen = app.current_screen

    screen.on_music_toggled(False)
    assert app.audio.music_enabled is False
    screen.on_music_toggled(True)
    assert app.audio.music_enabled is True

    screen.on_sound_toggled(False)
    assert app.audio.sound_enabled is False
    screen.on_sound_toggled(True)
    assert app.audio.sound_enabled is True

    screen.on_music_volume(0.3)
    assert app.audio.music_volume == pytest.approx(0.3)
    screen.on_effects_volume(1.7)
    assert app.audio.effects_volume == pytest.approx(1.0)

    screen.on_fullscreen_toggled(False)
    assert app.settings["fullscreen"] is False
    screen.on_fullscreen_toggled(True)
    assert app.settings["fullscreen"] is True


def test_missing_card_asset_uses_a_placeholder(tmp_path: Path) -> None:
    """A missing image must not stop the board from drawing."""
    require_display()
    manager = AssetManager(assets_directory=tmp_path, cards_directory=tmp_path)
    root = tk.Tk()
    try:
        image = manager.card_face("missing.png", 80, 110)
        assert image.width() == 80
        assert manager.warnings
        assert manager.validate_required_assets()
    finally:
        root.destroy()


def test_missing_audio_files_degrade_silently(tmp_path: Path) -> None:
    """No music and no effects means no sound, not a crash."""
    manager = AudioManager(music_directory=tmp_path, effects_directory=tmp_path)
    try:
        assert manager.play_effect("first_match") is False
        manager.play_music()
        manager.stop_music()
        manager.register_match()
        manager.register_mismatch()
        assert manager.problems
    finally:
        manager.shutdown()


def test_missing_confirmation_effects_are_not_reported(tmp_path: Path) -> None:
    """The two setup effects are optional: absent files must not look like a fault."""
    from memory_match.interfaces import audio_manager as module

    if module.pygame is None:  # pragma: no cover - pygame is a dependency
        pytest.skip("pygame is not installed")

    for prefix in ("01", "02", "03", "04"):
        (tmp_path / f"{prefix}-recording.mp3").write_bytes(b"")
    (tmp_path / "menu_theme.mp3").write_bytes(b"")

    manager = AudioManager(music_directory=tmp_path, effects_directory=tmp_path)
    try:
        assert manager.problems == []
        assert manager.status_message == ""
        assert manager.play_effect("ready_prompt") is False
    finally:
        manager.shutdown()

    (tmp_path / "05-ready.mp3").write_bytes(b"")
    (tmp_path / "06-go.mp3").write_bytes(b"")
    manager = AudioManager(music_directory=tmp_path, effects_directory=tmp_path)
    try:
        assert "ready_prompt" in manager._effect_paths
        assert "ready_confirm" in manager._effect_paths
        assert manager.problems == []
    finally:
        manager.shutdown()


def test_audio_manager_survives_a_mixer_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    """A broken mixer leaves the game silent but running."""
    from memory_match.interfaces import audio_manager as module

    if module.pygame is None:  # pragma: no cover - pygame is a dependency
        pytest.skip("pygame is not installed")

    def explode():
        raise RuntimeError("no audio device")

    monkeypatch.setattr(module.pygame.mixer, "init", explode)
    manager = AudioManager()
    assert manager.available is False
    assert manager.play_effect("victory") is False
    manager.play_music()
    manager.shutdown()


def test_streak_only_changes_the_effect(monkeypatch: pytest.MonkeyPatch) -> None:
    """The streak counts matches and resets on a mismatch."""
    manager = AudioManager()
    played: list[str] = []
    monkeypatch.setattr(manager, "play_effect", lambda name: played.append(name) or True)
    try:
        assert manager.register_match() == 1
        assert manager.register_match() == 2
        assert manager.register_match() == 3
        manager.register_mismatch()
        assert manager.streak == 0
        manager.register_victory()
        manager.reset_streak()
        assert played == ["first_match", "streak", "streak", "mismatch", "victory"]
    finally:
        manager.shutdown()


def test_format_duration() -> None:
    """Seconds are shown as MM:SS and never go negative."""
    assert format_duration(0) == "00:00"
    assert format_duration(9) == "00:09"
    assert format_duration(75) == "01:15"
    assert format_duration(600) == "10:00"
    assert format_duration(-4) == "00:00"


def test_theme_scales_with_the_window() -> None:
    """Font sizes and spacing follow the window size."""
    small = theme.Theme(800, 500)
    large = theme.Theme(1920, 1080)
    assert small.scale < large.scale
    assert small.px(100) < large.px(100)
    heading = large.fonts.heading(theme.TITLE_SIZE)
    assert heading[0] == large.fonts.heading_family
    assert heading[1] < 0
