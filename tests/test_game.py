"""Test round behavior using actual shuffled boards and a controlled clock."""

from unittest.mock import Mock, patch

import pytest

from memory_match.core.game import Game
from memory_match.core.game_result import GameResult
from memory_match.core.player import Player
from memory_match.enums import CardState, GameStatus, SelectionResult


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Mock:
    """Control the timer without waiting in real time."""
    timer = Mock(return_value=100.0)
    monkeypatch.setattr("memory_match.core.game_statistics.time.monotonic", timer)
    return timer


@pytest.fixture
def game(clock: Mock) -> Game:
    """Prepare an easy round with a stopped clock."""
    return Game(Player("Gamal"), "easy")


def pairs(game: Game) -> list[tuple[int, int]]:
    """Group the assigned IDs by value independently of the shuffle."""
    groups: dict[str, list[int]] = {}
    for row in game.board.board:
        for card in row:
            assert card.card_id is not None
            groups.setdefault(card.card_value, []).append(card.card_id)
    return [(first, second) for first, second in groups.values()]


def mismatch(game: Game) -> tuple[int, int]:
    """Reveal two distinct values and leave them waiting."""
    first, second = [pair[0] for pair in pairs(game)[:2]]
    assert game.select_card(first) is SelectionResult.FIRST_CARD_SELECTED
    assert game.select_card(str(second)) is SelectionResult.PAIR_MISMATCHED
    return first, second


def complete(game: Game) -> None:
    """Play all pairs on a board with no prior matches."""
    for first, second in pairs(game):
        assert game.select_card(first) is SelectionResult.FIRST_CARD_SELECTED
        assert game.select_card(second) is SelectionResult.PAIR_MATCHED


def snapshot(game: Game) -> tuple[object, ...]:
    """Capture observable round state before a rejected selection."""
    stats = game.statistics
    return (
        game.status, game.first_card_id, game.second_card_id,
        stats.attempts, stats.remaining_pairs, stats.matched_pairs,
        stats.elapsed_time, game.score,
        tuple(card.card_state for row in game.board.board for card in row),
    )


def assert_rejected(game: Game, card_id: object, expected: SelectionResult) -> None:
    """Check both the rejection reason and the unchanged round."""
    before = snapshot(game)
    assert game.select_card(card_id) is expected  # type: ignore[arg-type]
    assert snapshot(game) == before


@pytest.mark.parametrize(
    "difficulty, total, score",
    [(" Easy ", 6, 1000), ("MEDIUM", 8, 1500), (" hard ", 12, 2000)],
)
def test_initial_round(difficulty: str, total: int, score: int, clock: Mock) -> None:
    """Normalize difficulty and initialize all public round data."""
    player = Player("Gamal")
    game = Game(player, difficulty)
    assert game.player is player
    assert game.difficulty == difficulty.strip().lower()
    assert game.status is GameStatus.READY
    assert game.first_card_id is game.second_card_id is None
    assert game.board.total_pairs == game.statistics.total_pairs == total
    assert game.statistics.remaining_pairs == total
    assert game.statistics.attempts == game.statistics.matched_pairs == 0
    assert game.statistics.elapsed_time == 0
    assert game.score == score
    assert all(c.card_state is CardState.HIDDEN for row in game.board.board for c in row)
    clock.assert_not_called()


@pytest.mark.parametrize("value, error", [("unknown", ValueError), (None, TypeError)])
def test_invalid_difficulty(value: object, error: type[Exception]) -> None:
    """Preserve the board's difficulty errors."""
    with pytest.raises(error):
        Game(Player("Gamal"), value)  # type: ignore[arg-type]


@pytest.mark.parametrize("name", [
    "player", "difficulty", "board", "statistics", "status",
    "first_card_id", "second_card_id", "score",
])
def test_read_only_properties(game: Game, name: str) -> None:
    """Reject direct reassignment of each property."""
    with pytest.raises(AttributeError):
        setattr(game, name, getattr(game, name))


@pytest.mark.parametrize("card_id", [1, "1", "01"])
def test_first_selection(game: Game, card_id: int | str, clock: Mock) -> None:
    """Store the actual integer ID and reject all equivalent selections."""
    assert game.select_card(card_id) is SelectionResult.FIRST_CARD_SELECTED
    clock.assert_called_once_with()
    assert game.status is GameStatus.PLAYING
    assert game.first_card_id == 1
    assert game.second_card_id is None
    assert game.board.get_card_by_id(1).card_state is CardState.REVEALED
    assert game.statistics.attempts == 0
    for equivalent in (1, "1", "01"):
        assert_rejected(game, equivalent, SelectionResult.SAME_CARD_SELECTED)
    clock.return_value = 107.0
    assert game.statistics.elapsed_time == 7


@pytest.mark.parametrize("value", [0, -1, 13, "abc", "", None, True, 1.5])
def test_invalid_id(game: Game, value: object, clock: Mock) -> None:
    """Reject invalid input before and during an attempt without changing time."""
    assert_rejected(game, value, SelectionResult.CARD_ID_NOT_FOUND)
    clock.assert_not_called()
    game.select_card(1)
    clock.return_value = 105.0
    assert_rejected(game, value, SelectionResult.CARD_ID_NOT_FOUND)
    clock.return_value = 109.0
    assert game.statistics.elapsed_time == 9


def test_match_and_reselection(game: Game, clock: Mock) -> None:
    """Count a match once and preserve a later selection on rejection."""
    (first, second), (third, _) = pairs(game)[:2]
    game.select_card(first)
    assert game.select_card(str(second)) is SelectionResult.PAIR_MATCHED
    assert game.status is GameStatus.PLAYING
    assert game.first_card_id is game.second_card_id is None
    assert game.statistics.attempts == game.statistics.matched_pairs == 1
    assert game.statistics.remaining_pairs == 5
    for card_id in (first, second):
        assert game.board.get_card_by_id(card_id).card_state is CardState.MATCHED
    assert_rejected(game, first, SelectionResult.CARD_ALREADY_MATCHED)
    clock.return_value = 120.0
    game.select_card(third)
    assert_rejected(game, second, SelectionResult.CARD_ALREADY_MATCHED)
    assert game.first_card_id == third
    assert game.statistics.elapsed_time == 20


def test_wait_and_resolution(game: Game, clock: Mock) -> None:
    """Keep both cards visible and the clock running until resolution."""
    first, second = mismatch(game)
    assert game.status is GameStatus.WAITING_TO_HIDE_CARDS
    assert (game.first_card_id, game.second_card_id) == (first, second)
    cards = [game.board.get_card_by_id(i) for i in (first, second)]
    assert all(card.card_state is CardState.REVEALED for card in cards)
    assert game.statistics.attempts == 1
    assert game.statistics.remaining_pairs == 6
    clock.return_value = 103.0
    assert game.statistics.elapsed_time == 3
    assert_rejected(game, 0, SelectionResult.CARD_ID_NOT_FOUND)
    for card_id in (first, second, pairs(game)[2][0]):
        assert_rejected(game, card_id, SelectionResult.SELECTION_DURING_WAIT)
    game.resolve_mismatch()
    assert game.status is GameStatus.PLAYING
    assert all(card.card_state is CardState.HIDDEN for card in cards)
    assert game.first_card_id is game.second_card_id is None
    assert game.statistics.attempts == 1
    assert game.statistics.remaining_pairs == 6
    clock.return_value = 105.0
    assert game.statistics.elapsed_time == 5
    with pytest.raises(RuntimeError):
        game.resolve_mismatch()


def test_wait_precedes_matched_card(game: Game) -> None:
    """Reject a previously matched card because the round is waiting."""
    (first, second), (third, _), (fourth, _) = pairs(game)[:3]
    for card_id in (first, second, third, fourth):
        game.select_card(card_id)
    assert_rejected(game, first, SelectionResult.SELECTION_DURING_WAIT)


def test_dynamic_score(game: Game, clock: Mock) -> None:
    """Apply time and extra-attempt penalties as thresholds are reached."""
    for _ in range(10):
        mismatch(game)
        game.resolve_mismatch()
    assert game.score == 1000
    mismatch(game)
    assert game.statistics.attempts == 11
    assert game.score == 900
    clock.return_value = 160.0
    assert game.score == 850
    clock.return_value = 220.0
    assert game.score == 800


@pytest.mark.parametrize(
    "difficulty, total, score",
    [("easy", 6, 850), ("medium", 8, 1275), ("hard", 12, 1700)],
)
def test_completion(
    difficulty: str, total: int, score: int, clock: Mock
) -> None:
    """Count the final match and capture the result before it is requested."""
    game = Game(Player("Gamal"), difficulty)
    stats = game.statistics
    with (
        patch.object(stats, "start_timer", wraps=stats.start_timer) as start,
        patch.object(stats, "stop_timer", wraps=stats.stop_timer) as stop,
        patch("memory_match.core.game.GameResult", wraps=GameResult) as result_class,
    ):
        for _ in range(5):
            mismatch(game)
            game.resolve_mismatch()
        result_class.assert_not_called()
        clock.return_value = 170.0
        complete(game)
        start.assert_called_once_with()
        stop.assert_called_once_with()
        result_class.assert_called_once()
        assert game.status is GameStatus.ENDED
        assert game.first_card_id is game.second_card_id is None
        assert stats.remaining_pairs == 0
        assert stats.matched_pairs == total
        assert stats.attempts == total + 5
        assert all(
            card.card_state is CardState.MATCHED
            for row in game.board.board for card in row
        )
        clock.return_value = 500.0
        assert stats.elapsed_time == 70
        assert game.score == score
        assert_rejected(game, 0, SelectionResult.CARD_ID_NOT_FOUND)
        assert_rejected(game, 1, SelectionResult.SELECTION_AFTER_GAME_END)
        result = game.get_result()
        assert result == GameResult("Gamal", difficulty, total + 5, 70, score)
        assert game.get_result() is result
        result_class.assert_called_once()
        with pytest.raises(RuntimeError):
            game.resolve_mismatch()
        stop.assert_called_once_with()


@pytest.mark.parametrize("status", list(GameStatus))
def test_restart(game: Game, status: GameStatus, clock: Mock) -> None:
    """Reset from each phase and verify that the next round is independent."""
    player, board, stats = game.player, game.board, game.statistics
    old_result = None
    if status is GameStatus.PLAYING:
        mismatch(game)
        game.resolve_mismatch()
        game.select_card(1)
    elif status is GameStatus.WAITING_TO_HIDE_CARDS:
        mismatch(game)
    elif status is GameStatus.ENDED:
        mismatch(game)
        game.resolve_mismatch()
        clock.return_value = 165.0
        complete(game)
        old_result = game.get_result()

    assert game.status is status
    if status is not GameStatus.ENDED:
        with pytest.raises(RuntimeError):
            game.get_result()
    if status in (GameStatus.READY, GameStatus.PLAYING):
        with pytest.raises(RuntimeError):
            game.resolve_mismatch()

    clock.return_value = 180.0
    game.restart()
    assert game.player is player
    assert game.difficulty == "easy"
    assert game.board is not board
    assert game.statistics is stats
    assert game.status is GameStatus.READY
    assert game.first_card_id is game.second_card_id is None
    assert stats.attempts == stats.matched_pairs == stats.elapsed_time == 0
    assert stats.remaining_pairs == stats.total_pairs == 6
    assert game.score == 1000
    assert all(c.card_state is CardState.HIDDEN for row in game.board.board for c in row)
    with pytest.raises(RuntimeError):
        game.get_result()
    with pytest.raises(RuntimeError):
        game.resolve_mismatch()

    clock.return_value = 200.0
    assert stats.elapsed_time == 0
    assert game.select_card(1) is SelectionResult.FIRST_CARD_SELECTED
    clock.return_value = 203.0
    assert stats.elapsed_time == 3
    if old_result is not None:
        assert old_result == GameResult("Gamal", "easy", 7, 65, 950)