"""Test score calculation independently of the game classes."""

import pytest

from memory_match.config import DIFFICULTY_SETTINGS, TIME_PENALTIES
from memory_match.core.scoring import calculate_score


@pytest.mark.parametrize(
    "difficulty, expected",
    [
        pytest.param("easy", 1000, id="easy-initial"),
        pytest.param("medium", 1500, id="medium-initial"),
        pytest.param("hard", 2000, id="hard-initial"),
    ],
)
def test_initial_score(difficulty: str, expected: int) -> None:
    """Each difficulty starts with its full score."""
    assert calculate_score(difficulty, 0, 0) == expected


@pytest.mark.parametrize(
    "difficulty, attempts, expected",
    [
        pytest.param("easy", 6, 1000, id="easy-perfect"),
        pytest.param("medium", 8, 1500, id="medium-perfect"),
        pytest.param("hard", 12, 2000, id="hard-perfect"),
    ],
)
def test_perfect_performance(
    difficulty: str, attempts: int, expected: int
) -> None:
    """A perfect round under a minute earns full points."""
    assert calculate_score(difficulty, attempts, 45) == expected


@pytest.mark.parametrize(
    "elapsed_time, expected",
    [
        pytest.param(59, 1000, id="before-60-seconds"),
        pytest.param(60, 950, id="at-60-seconds"),
        pytest.param(61, 950, id="after-60-seconds"),
        pytest.param(119, 950, id="before-120-seconds"),
        pytest.param(120, 900, id="at-120-seconds"),
        pytest.param(121, 900, id="after-120-seconds"),
        pytest.param(179, 900, id="before-180-seconds"),
        pytest.param(180, 850, id="at-180-seconds"),
        pytest.param(181, 850, id="after-180-seconds"),
    ],
)
def test_time_thresholds(elapsed_time: int, expected: int) -> None:
    """Apply only the highest time penalty reached, including its boundary."""
    assert calculate_score("easy", 6, elapsed_time) == expected


@pytest.mark.parametrize(
    "extra_attempts, expected",
    [
        pytest.param(4, 1000, id="before-5-extra"),
        pytest.param(5, 900, id="at-5-extra"),
        pytest.param(6, 900, id="after-5-extra"),
        pytest.param(9, 900, id="before-10-extra"),
        pytest.param(10, 800, id="at-10-extra"),
        pytest.param(11, 800, id="after-10-extra"),
        pytest.param(14, 800, id="before-15-extra"),
        pytest.param(15, 700, id="at-15-extra"),
        pytest.param(16, 700, id="after-15-extra"),
    ],
)
def test_extra_attempt_thresholds(extra_attempts: int, expected: int) -> None:
    """Apply only the highest attempt penalty beyond the six easy pairs."""
    assert calculate_score("easy", 6 + extra_attempts, 30) == expected


@pytest.mark.parametrize(
    "attempts",
    [
        pytest.param(11, id="below-pair-count"),
        pytest.param(12, id="equal-to-pair-count"),
    ],
)
def test_no_extra_attempts(attempts: int) -> None:
    """Attempts up to the pair count leave the time deduction unchanged."""
    assert calculate_score("hard", attempts, 60) == 1900


@pytest.mark.parametrize(
    "difficulty, attempts, elapsed_time, expected",
    [
        pytest.param("easy", 11, 60, 850, id="easy-first-bands"),
        pytest.param("medium", 18, 130, 1050, id="medium-second-bands"),
        pytest.param("hard", 17, 180, 1500, id="hard-mixed-bands"),
    ],
)
def test_both_deductions_use_initial_score(
    difficulty: str, attempts: int, elapsed_time: int, expected: int
) -> None:
    """Deduct both percentages from the initial score independently."""
    assert calculate_score(difficulty, attempts, elapsed_time) == expected


@pytest.mark.parametrize(
    "attempts, elapsed_time, expected",
    [
        pytest.param(21, 180, 550, id="both-maximum-thresholds"),
        pytest.param(6, 10**12, 850, id="extreme-time"),
        pytest.param(10**12, 30, 700, id="extreme-attempts"),
        pytest.param(10**12, 10**12, 550, id="both-extreme"),
    ],
)
def test_penalties_are_capped(
    attempts: int, elapsed_time: int, expected: int
) -> None:
    """Penalties stop increasing once the final thresholds are reached."""
    assert calculate_score("easy", attempts, elapsed_time) == expected


@pytest.mark.parametrize("difficulty", ["easy", "medium", "hard"])
def test_score_is_non_negative(
    difficulty: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Clamp the score to zero when combined penalties reach 110%."""
    monkeypatch.setitem(TIME_PENALTIES, 180, 80)
    assert calculate_score(difficulty, 30, 180) == 0


def test_fractional_score_is_truncated(monkeypatch: pytest.MonkeyPatch) -> None:
    """A 5% deduction from 1001 leaves 950.95, which truncates to 950."""
    monkeypatch.setitem(DIFFICULTY_SETTINGS["easy"], "initial_score", 1001)
    assert calculate_score("easy", 6, 60) == 950


def test_score_is_integer() -> None:
    """Return an integer after applying both deductions."""
    assert type(calculate_score("medium", 13, 60)) is int


def test_identical_inputs_give_consistent_scores() -> None:
    """A calculation for another round does not affect a repeated call."""
    first_score = calculate_score("medium", 18, 130)
    calculate_score("hard", 27, 180)
    assert calculate_score("medium", 18, 130) == first_score