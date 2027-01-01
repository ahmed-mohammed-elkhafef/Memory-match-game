"""Represent one memory card and its allowed state transitions."""

from memory_match.enums import CardState


class Card:
    """A card with an image name, a write-once ID and a controlled state."""

    def __init__(self, card_value: str) -> None:
        """Create a hidden card with a stripped, non-empty value."""
        if not isinstance(card_value, str):
            raise TypeError("Card value must be a string.")

        card_value = card_value.strip()
        if not card_value:
            raise ValueError("Card value cannot be empty.")

        self.__card_id: int | None = None
        self.__card_value: str = card_value
        self.__card_state: CardState = CardState.HIDDEN

    @property
    def card_id(self) -> int | None:
        """Return the assigned ID or None before assignment."""
        return self.__card_id

    @card_id.setter
    def card_id(self, value: int) -> None:
        """Assign a positive integer ID once."""
        if self.__card_id is not None:
            raise RuntimeError("Card ID is already assigned.")
        if type(value) is not int:
            raise TypeError("Card ID must be an integer.")
        if value <= 0:
            raise ValueError("Card ID must be positive.")
        self.__card_id = value

    @property
    def card_value(self) -> str:
        """Return the image name used for matching."""
        return self.__card_value

    @property
    def card_state(self) -> CardState:
        """Return the current state."""
        return self.__card_state

    def reveal(self) -> CardState:
        """Reveal a hidden card and return its new state."""
        if self.__card_state is not CardState.HIDDEN:
            raise RuntimeError("Only a hidden card can be revealed.")
        self.__card_state = CardState.REVEALED
        return self.__card_state

    def hide(self) -> CardState:
        """Hide a revealed card and return its new state."""
        if self.__card_state is not CardState.REVEALED:
            raise RuntimeError("Only a revealed card can be hidden.")
        self.__card_state = CardState.HIDDEN
        return self.__card_state

    def mark_matched(self) -> CardState:
        """Mark a revealed card as matched and return its new state."""
        if self.__card_state is not CardState.REVEALED:
            raise RuntimeError("Only a revealed card can be marked as matched.")
        self.__card_state = CardState.MATCHED
        return self.__card_state

    def matches(self, other_card: "Card") -> bool:
        """Return whether both cards have the same value."""
        if not isinstance(other_card, Card):
            raise TypeError("Expected a Card object.")
        return self.card_value == other_card.card_value