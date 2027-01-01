"""Test the values, types and immutability of a completed game result."""

from dataclasses import FrozenInstanceError

import pytest

from memory_match.core.game_result import GameResult


def test_game_result_stores_all_values() -> None:
    """Verify that each field stores the value supplied at creation."""
    result = GameResult("Gamal", "easy", 8, 42, 1000)

    assert result.player_name == "Gamal"
    assert result.difficulty == "easy"
    assert result.attempts == 8
    assert result.elapsed_time == 42
    assert result.score == 1000


def test_game_result_attribute_types() -> None:
    """Verify the types of all five stored values."""
    result = GameResult("Gamal", "easy", 8, 42, 1000)

    assert type(result.player_name) is str
    assert type(result.difficulty) is str
    assert type(result.attempts) is int
    assert type(result.elapsed_time) is int
    assert type(result.score) is int


@pytest.mark.parametrize(
    "attribute, new_value",
    [
        ("player_name", "Omar"),
        ("difficulty", "hard"),
        ("attempts", 12),
        ("elapsed_time", 65),
        ("score", 950),
    ],
)
def test_game_result_attribute_is_frozen(attribute: str, new_value: str | int) -> None:
    """Verify that reassigning each field raises FrozenInstanceError."""
    result = GameResult("Gamal", "easy", 8, 42, 1000)

    with pytest.raises(FrozenInstanceError):
        setattr(result, attribute, new_value)