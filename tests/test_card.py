"""Test card validation, state transitions and matching."""

import pytest

from memory_match.core.card import Card
from memory_match.enums import CardState


def test_initial_card() -> None:
    """A new card starts hidden with a stripped name and no ID."""
    card = Card("  apple\t")
    assert card.card_value == "apple"
    assert card.card_id is None
    assert card.card_state is CardState.HIDDEN


@pytest.mark.parametrize("value", [None, 1, [], True])
def test_non_string_value(value: object) -> None:
    """Reject non-string image names."""
    with pytest.raises(TypeError):
        Card(value)


@pytest.mark.parametrize("value", ["", " \t\n"])
def test_blank_value(value: str) -> None:
    """Reject values that are empty after stripping whitespace."""
    with pytest.raises(ValueError):
        Card(value)


@pytest.mark.parametrize("value", ["apple.png", "images/apple", r"images\apple"])
def test_non_empty_value(value: str) -> None:
    """Keep extensions and path separators when stripping whitespace."""
    assert Card(f" {value} ").card_value == value


@pytest.mark.parametrize("value", [None, "1", 1.0, True])
def test_invalid_id_type(value: object) -> None:
    """An invalid type leaves the ID unassigned."""
    card = Card("apple")
    with pytest.raises(TypeError):
        card.card_id = value
    assert card.card_id is None


@pytest.mark.parametrize("value", [0, -1])
def test_non_positive_id(value: int) -> None:
    """A failed assignment still allows a valid ID later."""
    card = Card("apple")
    with pytest.raises(ValueError):
        card.card_id = value
    assert card.card_id is None
    card.card_id = 1
    assert card.card_id == 1


@pytest.mark.parametrize("new_id", [1, 2])
def test_write_once_id(new_id: int) -> None:
    """Reject repeated assignment even if the ID is unchanged."""
    card = Card("apple")
    card.card_id = 1
    with pytest.raises(RuntimeError):
        card.card_id = new_id
    assert card.card_id == 1


def test_read_only_properties() -> None:
    """Direct writes cannot change the value or state."""
    card = Card("apple")
    with pytest.raises(AttributeError):
        card.card_value = "banana"
    with pytest.raises(AttributeError):
        card.card_state = CardState.MATCHED
    assert card.card_value == "apple"
    assert card.card_state is CardState.HIDDEN


def test_valid_transitions() -> None:
    """Every valid transition returns and stores the new state."""
    card = Card("apple")
    assert card.reveal() is CardState.REVEALED
    assert card.card_state is CardState.REVEALED
    assert card.hide() is CardState.HIDDEN
    assert card.card_state is CardState.HIDDEN
    assert card.reveal() is CardState.REVEALED
    assert card.mark_matched() is CardState.MATCHED
    assert card.card_state is CardState.MATCHED


@pytest.mark.parametrize(
    "state, operation",
    [
        (CardState.HIDDEN, "hide"),
        (CardState.HIDDEN, "mark_matched"),
        (CardState.REVEALED, "reveal"),
        (CardState.MATCHED, "reveal"),
        (CardState.MATCHED, "hide"),
        (CardState.MATCHED, "mark_matched"),
    ],
)
def test_invalid_transition(state: CardState, operation: str) -> None:
    """Rejected operations preserve the original state."""
    card = Card("apple")
    if state is not CardState.HIDDEN:
        card.reveal()
    if state is CardState.MATCHED:
        card.mark_matched()

    with pytest.raises(RuntimeError):
        getattr(card, operation)()
    assert card.card_state is state


def test_matching_and_independence() -> None:
    """Equal values match even when IDs and states differ."""
    first = Card("apple")
    second = Card("apple")
    first.card_id = 1
    second.card_id = 2
    first.reveal()
    assert first.matches(second) is True
    assert first.matches(Card("banana")) is False
    assert first.card_state is CardState.REVEALED
    assert second.card_state is CardState.HIDDEN
    assert first.card_id == 1
    assert second.card_id == 2


@pytest.mark.parametrize("other", [None, "apple", 1])
def test_matches_rejects_non_card(other: object) -> None:
    """Invalid comparisons raise TypeError without changing state."""
    card = Card("apple")
    with pytest.raises(TypeError):
        card.matches(other)
    assert card.card_state is CardState.HIDDEN