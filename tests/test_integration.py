"""Exercise real rounds, JSON persistence and leaderboard rankings together."""

from pathlib import Path
from unittest.mock import Mock

import pytest

from memory_match.core.game import Game
from memory_match.core.game_result import GameResult
from memory_match.core.player import Player
from memory_match.enums import CardState, GameStatus, SelectionResult
from memory_match.persistence import storage
from memory_match.persistence.leaderboard import Leaderboard
from memory_match.persistence.storage import StorageManager


@pytest.fixture
def manager(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> StorageManager:
    """Redirect all storage instances before constructing the first one."""
    monkeypatch.setattr(storage, "RESULTS_FILE_PATH", tmp_path / "results.json")
    return StorageManager()


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Mock:
    """Control the elapsed time of successive rounds without sleeping."""
    timer = Mock(return_value=100.0)
    monkeypatch.setattr("memory_match.core.game_statistics.time.monotonic", timer)
    return timer


def pairs(game: Game) -> list[tuple[int, int]]:
    """Group hidden cards by value using their assigned IDs."""
    groups: dict[str, list[int]] = {}
    for row in game.board.board:
        for card in row:
            if card.card_state is CardState.HIDDEN:
                assert card.card_id is not None
                groups.setdefault(card.card_value, []).append(card.card_id)
    return [(first, second) for first, second in groups.values()]


def mismatch(game: Game) -> None:
    """Select cards from two different pairs and leave them visible."""
    (first, _), (second, _) = pairs(game)[:2]
    assert game.select_card(first) is SelectionResult.FIRST_CARD_SELECTED
    assert game.select_card(second) is SelectionResult.PAIR_MISMATCHED


def complete_game(game: Game, clock: Mock, seconds: int, mistakes: int = 0) -> GameResult:
    """Play a fresh round and advance the clock before the final match."""
    matches = pairs(game)
    for index, (first, second) in enumerate(matches):
        # Use up any remaining mistakes while two distinct pairs are still hidden.
        count = mistakes if index == len(matches) - 2 else min(mistakes, 1)
        for _ in range(count):
            mismatch(game)
            game.resolve_mismatch()
        mistakes -= count
        assert game.select_card(first) is SelectionResult.FIRST_CARD_SELECTED
        if index == len(matches) - 1:
            clock.return_value += seconds
        assert game.select_card(second) is SelectionResult.PAIR_MATCHED
    return game.get_result()


@pytest.mark.parametrize(
    "difficulty, attempts, score",
    [("easy", 6, 1000), ("medium", 8, 1500), ("hard", 12, 2000)],
)
def test_complete_game_and_persist_result(
    manager: StorageManager, clock: Mock, difficulty: str, attempts: int, score: int
) -> None:
    """Reopen a perfect round and find it at the top of its difficulty."""
    game = Game(Player("Gamal"), difficulty)
    result = complete_game(game, clock, 45)
    assert game.status is GameStatus.ENDED
    assert game.statistics.matched_pairs == attempts
    assert game.statistics.remaining_pairs == 0
    assert all(card.card_state is CardState.MATCHED for row in game.board.board for card in row)

    expected = GameResult("Gamal", difficulty, attempts, 45, score)
    assert result == expected
    assert manager.save_result(result) is True
    reopened = StorageManager()
    assert reopened.load_results() == [expected]
    assert Leaderboard(reopened).get_rankings(difficulty) == [(1, expected)]


def test_mixed_gameplay_and_final_score(manager: StorageManager, clock: Mock) -> None:
    """Preserve both time and attempt deductions through storage and ranking."""
    game = Game(Player("Gamal"), "easy")
    result = complete_game(game, clock, 120, mistakes=5)
    assert game.statistics.attempts == 11
    assert game.statistics.matched_pairs == 6
    assert game.statistics.remaining_pairs == 0
    assert game.score == 800

    expected = GameResult("Gamal", "easy", 11, 120, 800)
    assert result == expected
    assert manager.save_result(result) is True
    reopened = StorageManager()
    assert reopened.load_results() == [expected]
    assert Leaderboard(reopened).get_rankings("easy") == [(1, expected)]


@pytest.mark.parametrize("status", [GameStatus.PLAYING, GameStatus.WAITING_TO_HIDE_CARDS])
def test_restart_during_gameplay(
    manager: StorageManager, clock: Mock, status: GameStatus
) -> None:
    """Discard a partial round and save only the new round's statistics."""
    player = Player("Gamal")
    game = Game(player, "easy")
    first, second = pairs(game)[0]
    game.select_card(first)
    game.select_card(second)
    if status is GameStatus.WAITING_TO_HIDE_CARDS:
        mismatch(game)
    clock.return_value += 75
    assert game.status is status

    game.restart()
    assert game.player is player
    assert game.difficulty == "easy"
    assert game.statistics.elapsed_time == 0
    assert game.statistics.attempts == 0
    assert game.statistics.matched_pairs == 0

    result = complete_game(game, clock, 45)
    assert manager.save_result(result) is True
    assert StorageManager().load_results() == [GameResult("Gamal", "easy", 6, 45, 1000)]


def test_multiple_players_and_rounds(manager: StorageManager, clock: Mock) -> None:
    """Keep recording order and refresh rankings on the same leaderboard."""
    leaderboard = Leaderboard(manager)
    gamal = Player("Gamal")
    rounds = [
        (gamal, "easy", 40, 0),
        (Player("Ahmed"), "easy", 50, 1),
        (gamal, "easy", 70, 5),
        (Player("Mona"), "medium", 45, 0),
    ]
    expected = [
        GameResult("Gamal", "easy", 6, 40, 1000),
        GameResult("Ahmed", "easy", 7, 50, 1000),
        GameResult("Gamal", "easy", 11, 70, 850),
        GameResult("Mona", "medium", 8, 45, 1500),
    ]
    assert leaderboard.get_rankings("easy") == []
    for player, difficulty, seconds, mistakes in rounds:
        result = complete_game(Game(player, difficulty), clock, seconds, mistakes)
        assert manager.save_result(result) is True

    assert StorageManager().load_results() == expected
    assert leaderboard.get_rankings("easy") == [
        (1, expected[0]), (2, expected[1]), (3, expected[2])
    ]


def test_independent_difficulty_rankings(manager: StorageManager, clock: Mock) -> None:
    """Rank each difficulty independently within one shared results file."""
    expected = [
        GameResult("Gamal", "easy", 6, 40, 1000),
        GameResult("Mona", "medium", 8, 45, 1500),
        GameResult("Omar", "hard", 12, 50, 2000),
    ]
    for record in expected:
        game = Game(Player(record.player_name), record.difficulty)
        result = complete_game(game, clock, record.elapsed_time)
        assert manager.save_result(result) is True

    leaderboard = Leaderboard(manager)
    for record in expected:
        assert leaderboard.get_rankings(record.difficulty) == [(1, record)]


def test_ranking_priorities_and_complete_ties(manager: StorageManager, clock: Mock) -> None:
    """Order tied names alphabetically without splitting their shared rank."""
    for name, seconds, mistakes in [
        ("Ali", 30, 5),
        ("Omar", 50, 0),
        ("Mona", 40, 1),
        ("Gamal", 40, 0),
        ("Ahmed", 40, 0),
    ]:
        result = complete_game(Game(Player(name), "easy"), clock, seconds, mistakes)
        assert manager.save_result(result) is True

    assert Leaderboard(manager).get_rankings("easy") == [
        (1, GameResult("Ahmed", "easy", 6, 40, 1000)),
        (1, GameResult("Gamal", "easy", 6, 40, 1000)),
        (3, GameResult("Mona", "easy", 7, 40, 1000)),
        (4, GameResult("Omar", "easy", 6, 50, 1000)),
        (5, GameResult("Ali", "easy", 11, 30, 900)),
    ]


@pytest.mark.parametrize(
    "status", [GameStatus.READY, GameStatus.PLAYING, GameStatus.WAITING_TO_HIDE_CARDS]
)
def test_incomplete_game_result_protection(
    manager: StorageManager, clock: Mock, status: GameStatus
) -> None:
    """Keep an earlier result intact when an unfinished round has no result."""
    saved = complete_game(Game(Player("Gamal"), "easy"), clock, 40)
    assert manager.save_result(saved) is True

    game = Game(Player("Ahmed"), "easy")
    if status is GameStatus.PLAYING:
        game.select_card(pairs(game)[0][0])
    elif status is GameStatus.WAITING_TO_HIDE_CARDS:
        mismatch(game)
    assert game.status is status
    with pytest.raises(RuntimeError):
        game.get_result()
    assert StorageManager().load_results() == [saved]
