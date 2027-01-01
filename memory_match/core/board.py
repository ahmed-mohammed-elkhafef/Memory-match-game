"""Generate a memory board and locate cards by their position IDs."""

import random

from memory_match import config
from memory_match.core.card import Card
from memory_match.utils.shuffle import get_shuffled_list


class Board:
    """Arrange independent pairs of cards for a selected difficulty."""

    def __init__(self, difficulty: str) -> None:
        """Build a shuffled board using the configured dimensions."""
        if not isinstance(difficulty, str):
            raise TypeError("Difficulty must be a string.")

        difficulty = difficulty.strip().lower()
        if difficulty not in config.DIFFICULTY_SETTINGS:
            raise ValueError("Unknown difficulty.")

        settings = config.DIFFICULTY_SETTINGS[difficulty]
        self.__rows: int = settings["rows"]
        self.__columns: int = settings["columns"]
        self.__total_pairs: int = self.__rows * self.__columns // 2
        self.__board: list[list[Card]] = self.__create_board()

    @property
    def rows(self) -> int:
        """Return the number of rows."""
        return self.__rows

    @property
    def columns(self) -> int:
        """Return the number of columns."""
        return self.__columns

    @property
    def total_pairs(self) -> int:
        """Return the number of pairs on the board."""
        return self.__total_pairs

    @property
    def board(self) -> list[list[Card]]:
        """Return independent row lists containing the original cards."""
        return [row.copy() for row in self.__board]

    def __generate_cards(self) -> list[Card]:
        """Select distinct filenames and create two cards for each one."""
        values = tuple(name.strip().lower() for name in config.CARD_VALUES)
        if len(set(values)) != len(values):
            raise ValueError("Card filenames must be unique.")

        selected = random.sample(values, self.__total_pairs)
        return [Card(value) for value in selected for _ in range(2)]

    def __create_board(self) -> list[list[Card]]:
        """Shuffle the cards, assign position IDs and build the rows."""
        cards = get_shuffled_list(self.__generate_cards())
        for card_id, card in enumerate(cards, start=1):
            card.card_id = card_id

        return [
            cards[start:start + self.__columns]
            for start in range(0, len(cards), self.__columns)
        ]

    def get_card_by_id(self, card_id: int | str) -> Card:
        """Return the original card at a valid one-based position."""
        if isinstance(card_id, str):
            card_id = int(card_id)
        elif isinstance(card_id, bool) or not isinstance(card_id, int):
            raise TypeError("Card ID must be an integer or an integer string.")

        if not 1 <= card_id <= self.__rows * self.__columns:
            raise ValueError("Card ID is outside the board.")

        row, column = divmod(card_id - 1, self.__columns)
        return self.__board[row][column]