"""Test board construction, card lookup and access to the board structure."""

from collections import Counter
from unittest.mock import patch

import pytest

from memory_match import config
from memory_match.core.board import Board
from memory_match.core.card import Card
from memory_match.enums import CardState


@pytest.mark.parametrize(
    "difficulty, rows, columns, pairs",
    [("easy", 3, 4, 6), ("medium", 4, 4, 8), ("hard", 4, 6, 12)],
)
def test_board_is_ready_on_initialization(
    difficulty: str, rows: int, columns: int, pairs: int
) -> None:
    board = Board(difficulty)
    grid = board.board

    assert (board.rows, board.columns, board.total_pairs) == (rows, columns, pairs)
    assert isinstance(grid, list)
    assert len(grid) == rows
    for row in grid:
        assert isinstance(row, list)
        assert len(row) == columns

    cards = [card for row in grid for card in row]
    assert len(cards) == rows * columns
    assert all(isinstance(card, Card) for card in cards)
    assert all(card.card_state is CardState.HIDDEN for card in cards)
    assert len({id(card) for card in cards}) == len(cards)
    counts = Counter(card.card_value for card in cards)
    assert set(counts).issubset(config.CARD_VALUES)
    assert len(counts) == pairs
    assert set(counts.values()) == {2}


@pytest.mark.parametrize(
    "difficulty, pairs", [(" EASY ", 6), ("MeDiUm", 8), ("  Hard", 12)]
)
def test_difficulty_is_normalized(difficulty: str, pairs: int) -> None:
    assert Board(difficulty).total_pairs == pairs


@pytest.mark.parametrize("difficulty", [None, True, 2, 1.5, []])
def test_non_string_difficulty_raises_type_error(difficulty: object) -> None:
    with pytest.raises(TypeError):
        Board(difficulty)


@pytest.mark.parametrize("difficulty", ["", "   ", "expert"])
def test_unknown_difficulty_raises_value_error(difficulty: str) -> None:
    with pytest.raises(ValueError):
        Board(difficulty)


def test_revealing_one_card_leaves_its_partner_hidden() -> None:
    board = Board("easy")
    first = board.get_card_by_id(1)
    partner = next(
        card for row in board.board for card in row
        if card is not first and card.card_value == first.card_value
    )
    first.reveal()
    assert first.card_state is CardState.REVEALED
    assert partner.card_state is CardState.HIDDEN


@pytest.mark.parametrize("difficulty, pairs", [("easy", 6), ("medium", 8), ("hard", 12)])
def test_board_samples_values_without_replacement(difficulty: str, pairs: int) -> None:
    selected = list(config.CARD_VALUES[-pairs:])
    with patch("memory_match.core.board.random.sample", return_value=selected) as sample:
        board = Board(difficulty)

    sample.assert_called_once_with(config.CARD_VALUES, pairs)
    assert {card.card_value for row in board.board for card in row} == set(selected)


def test_normalized_filenames_are_sampled_and_stored(monkeypatch: pytest.MonkeyPatch) -> None:
    expected = config.CARD_VALUES[:6]
    raw = tuple(f"  {name.upper()}  " for name in expected)
    monkeypatch.setattr(config, "CARD_VALUES", raw)
    with patch("memory_match.core.board.random.sample", return_value=list(expected)) as sample:
        board = Board("easy")

    sample.assert_called_once_with(expected, 6)
    assert {card.card_value for row in board.board for card in row} == set(expected)


@pytest.mark.parametrize("duplicate", ["a.png", " a.png ", "A.PNG", " A.Png "])
def test_duplicate_filenames_are_rejected_before_sampling(
    monkeypatch: pytest.MonkeyPatch, duplicate: str
) -> None:
    values = ("a.png", "b.png", "c.png", "d.png", "e.png", "f.png", duplicate)
    monkeypatch.setattr(config, "CARD_VALUES", values)
    with patch("memory_match.core.board.random.sample") as sample:
        with pytest.raises(ValueError):
            Board("easy")
        sample.assert_not_called()


def test_insufficient_filenames_raise_value_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(config, "CARD_VALUES", config.CARD_VALUES[:5])
    with pytest.raises(ValueError):
        Board("easy")


def test_ids_are_assigned_to_the_shuffled_cards() -> None:
    def reverse_cards(cards: list[Card]) -> list[Card]:
        assert len(cards) == 12
        assert all(card.card_id is None for card in cards)
        return cards[::-1]

    with patch("memory_match.core.board.get_shuffled_list", side_effect=reverse_cards) as shuffle:
        board = Board("easy")

    shuffle.assert_called_once()
    original = shuffle.call_args.args[0]
    result = [card for row in board.board for card in row]
    for position, card in enumerate(result, start=1):
        assert card is original[-position]
        assert card.card_id == position


@pytest.mark.parametrize("difficulty", ["easy", "medium", "hard"])
def test_row_major_ids_and_lookup_for_every_position(difficulty: str) -> None:
    board = Board(difficulty)
    cards = [card for row in board.board for card in row]
    for position, card in enumerate(cards, start=1):
        assert card.card_id == position
        assert board.get_card_by_id(position) is card
        assert board.get_card_by_id(str(position)) is card


@pytest.mark.parametrize("card_id", [0, -1, 13, "0", "-2", "13", "", "abc", "5.5", "  "])
def test_invalid_id_values_raise_value_error(card_id: int | str) -> None:
    board = Board("easy")
    with pytest.raises(ValueError):
        board.get_card_by_id(card_id)


@pytest.mark.parametrize("card_id", [True, False, None, 5.0, 5.9, [], {}, (1,), b"1"])
def test_unsupported_id_types_raise_type_error(card_id: object) -> None:
    board = Board("easy")
    with pytest.raises(TypeError):
        board.get_card_by_id(card_id)


@pytest.mark.parametrize("name", ["rows", "columns", "total_pairs", "board"])
def test_properties_are_read_only(name: str) -> None:
    board = Board("easy")
    with pytest.raises(AttributeError):
        setattr(board, name, getattr(board, name))


def test_changing_outer_list_does_not_change_board() -> None:
    board = Board("easy")
    grid = board.board
    grid.clear()
    assert len(board.board) == 3


def test_changing_rows_does_not_change_board() -> None:
    board = Board("easy")
    grid = board.board
    for row in grid:
        row.clear()
    assert [len(row) for row in board.board] == [4, 4, 4]


def test_copied_rows_share_cards_and_show_state_changes() -> None:
    board = Board("easy")
    grid = board.board
    first = board.get_card_by_id(1)
    assert grid[0][0] is first
    first.reveal()
    assert grid[0][0].card_state is CardState.REVEALED
    assert board.board[0][0].card_state is CardState.REVEALED