"""Define card states, game phases, and card selection results."""

from enum import Enum, auto, unique


@unique
class CardState(Enum):
    """Describe the current state of a single card."""

    HIDDEN = auto()
    REVEALED = auto()
    MATCHED = auto()


@unique
class GameStatus(Enum):
    """Track the current phase of a game.

    WAITING_TO_HIDE_CARDS blocks selections until a mismatched pair is hidden.
    """

    READY = auto()
    PLAYING = auto()
    WAITING_TO_HIDE_CARDS = auto()
    ENDED = auto()


@unique
class SelectionResult(Enum):
    """Describe the outcome of a single card selection.

    CARD_ALREADY_MATCHED means the selected card was matched earlier.
    PAIR_MATCHED and PAIR_MISMATCHED describe a new comparison.
    """

    FIRST_CARD_SELECTED = auto()
    SAME_CARD_SELECTED = auto()
    CARD_ALREADY_MATCHED = auto()
    CARD_ID_NOT_FOUND = auto()
    SELECTION_DURING_WAIT = auto()
    SELECTION_AFTER_GAME_END = auto()
    PAIR_MATCHED = auto()
    PAIR_MISMATCHED = auto()