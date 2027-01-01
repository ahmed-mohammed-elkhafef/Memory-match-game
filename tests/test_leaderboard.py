"""Test leaderboard rankings with real game results and mocked storage."""

from unittest.mock import Mock, call

import pytest

from memory_match.core.game_result import GameResult
from memory_match.persistence.leaderboard import Leaderboard
from memory_match.persistence.storage import StorageManager


@pytest.fixture
def storage() -> Mock:
    """Provide a storage mock with an empty result history."""
    manager = Mock(spec=StorageManager)
    manager.load_results.return_value = []
    return manager


@pytest.fixture
def leaderboard(storage: Mock) -> Leaderboard:
    """Use the same storage mock throughout each test."""
    return Leaderboard(storage)


def test_empty_results(leaderboard: Leaderboard) -> None:
    assert leaderboard.get_rankings("easy") == []


def test_no_results_for_difficulty(leaderboard: Leaderboard, storage: Mock) -> None:
    storage.load_results.return_value = [GameResult("Ali", "hard", 15, 80, 1800)]
    assert leaderboard.get_rankings("medium") == []


def test_single_result(leaderboard: Leaderboard, storage: Mock) -> None:
    result = GameResult("Ali", "easy", 8, 40, 950)
    storage.load_results.return_value = [result]
    assert leaderboard.get_rankings("easy") == [(1, result)]


def test_filter_by_difficulty(leaderboard: Leaderboard, storage: Mock) -> None:
    medium = GameResult("Mona", "medium", 12, 70, 1350)
    storage.load_results.return_value = [
        GameResult("Omar", "hard", 15, 90, 1900),
        medium,
        GameResult("Ali", "easy", 8, 40, 950),
    ]
    assert leaderboard.get_rankings("medium") == [(1, medium)]


def test_independent_rankings(leaderboard: Leaderboard, storage: Mock) -> None:
    easy = GameResult("Ali", "easy", 8, 40, 950)
    hard = GameResult("Mona", "hard", 15, 90, 1900)
    other = GameResult("Omar", "hard", 18, 95, 1800)
    storage.load_results.return_value = [other, easy, hard]
    assert leaderboard.get_rankings("hard") == [(1, hard), (2, other)]
    assert leaderboard.get_rankings("easy") == [(1, easy)]


@pytest.mark.parametrize(
    "winner, runner_up",
    [
        pytest.param(
            GameResult("Ziad", "easy", 8, 40, 950),
            GameResult("Ali", "easy", 8, 40, 900),
            id="higher-score",
        ),
        pytest.param(
            GameResult("Ziad", "easy", 8, 35, 950),
            GameResult("Ali", "easy", 8, 40, 950),
            id="faster-time",
        ),
        pytest.param(
            GameResult("Ziad", "easy", 7, 40, 950),
            GameResult("Ali", "easy", 8, 40, 950),
            id="fewer-attempts",
        ),
        pytest.param(
            GameResult("Ziad", "easy", 10, 55, 950),
            GameResult("Ali", "easy", 7, 30, 900),
            id="score-before-time-and-attempts",
        ),
        pytest.param(
            GameResult("Ziad", "easy", 10, 35, 950),
            GameResult("Ali", "easy", 7, 40, 950),
            id="time-before-attempts",
        ),
    ],
)
def test_ranking_priority(
    leaderboard: Leaderboard, storage: Mock, winner: GameResult, runner_up: GameResult
) -> None:
    storage.load_results.return_value = [runner_up, winner]
    assert leaderboard.get_rankings("easy") == [(1, winner), (2, runner_up)]


@pytest.mark.parametrize(
    "scores, expected_ranks",
    [
        pytest.param([950, 950], [1, 1], id="two-tied"),
        pytest.param([950, 950, 950, 900], [1, 1, 1, 4], id="three-tied"),
        pytest.param([950, 950, 900, 850], [1, 1, 3, 4], id="skip-after-tie"),
        pytest.param(
            [950, 900, 900, 850, 850, 800], [1, 2, 2, 4, 4, 6], id="multiple-ties"
        ),
    ],
)
def test_competition_ranking(
    leaderboard: Leaderboard, storage: Mock, scores: list[int], expected_ranks: list[int]
) -> None:
    names = ["Ali", "Basma", "Dina", "Gamal", "Mona", "Omar"]
    storage.load_results.return_value = [
        GameResult(name, "easy", 8, 40, score) for name, score in zip(names, scores)
    ]
    rankings = leaderboard.get_rankings("easy")
    assert [rank for rank, result in rankings] == expected_ranks


def test_names_order_ties_without_changing_rank(
    leaderboard: Leaderboard, storage: Mock
) -> None:
    ali = GameResult("ali", "easy", 8, 40, 950)
    mona = GameResult("Mona", "easy", 8, 40, 950)
    storage.load_results.return_value = [mona, ali]
    assert leaderboard.get_rankings("easy") == [(1, ali), (1, mona)]


def test_identical_results_keep_recording_order(
    leaderboard: Leaderboard, storage: Mock
) -> None:
    first = GameResult("Ali", "easy", 8, 40, 950)
    second = GameResult("Ali", "easy", 8, 40, 950)
    storage.load_results.return_value = [first, second]
    rankings = leaderboard.get_rankings("easy")
    assert len(rankings) == 2
    assert rankings[0][1] is first
    assert rankings[1][1] is second


def test_all_results_returned_without_limit(
    leaderboard: Leaderboard, storage: Mock
) -> None:
    results = [GameResult("Ali", "easy", 8, 40, score) for score in range(900, 925)]
    storage.load_results.return_value = results
    expected = list(enumerate(reversed(results), start=1))
    assert leaderboard.get_rankings("easy") == expected


def test_original_objects_preserved(leaderboard: Leaderboard, storage: Mock) -> None:
    lower = GameResult("Ali", "easy", 9, 50, 900)
    higher = GameResult("Mona", "easy", 8, 40, 950)
    storage.load_results.return_value = [lower, higher]
    rankings = leaderboard.get_rankings("easy")
    assert rankings[0][1] is higher
    assert rankings[1][1] is lower


def test_load_on_every_request(leaderboard: Leaderboard, storage: Mock) -> None:
    leaderboard.get_rankings("easy")
    leaderboard.get_rankings("easy")
    leaderboard.get_rankings("hard")
    assert storage.load_results.call_args_list == [call(), call(), call()]


def test_new_results_on_next_request(leaderboard: Leaderboard, storage: Mock) -> None:
    original = GameResult("Ali", "easy", 9, 50, 900)
    new = GameResult("Mona", "easy", 8, 40, 950)
    storage.load_results.side_effect = [[original], [original, new]]
    assert leaderboard.get_rankings("easy") == [(1, original)]
    assert leaderboard.get_rankings("easy") == [(1, new), (2, original)]