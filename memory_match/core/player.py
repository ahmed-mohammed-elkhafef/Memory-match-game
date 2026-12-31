"""Represent a player in the memory match game."""

from memory_match.config import MAX_NAME_LENGTH, MIN_NAME_LENGTH


class Player:
    """Store a read-only player name."""

    _counter = 0

    def __init__(self, name: str | None = None) -> None:
        """Initialize the player with a supplied or generated name."""
        self.__name = self.__set_name(name)

    @property
    def name(self) -> str:
        """Return the player's name."""
        return self.__name

    def __generate_name(self) -> str:
        """Generate the next anonymous name."""
        Player._counter += 1
        return f"Anonymous {Player._counter}"

    def __set_name(self, name: str | None) -> str:
        """Return a generated name or validate and normalize a supplied name."""
        if name is None:
            return self.__generate_name()

        if not isinstance(name, str):
            raise TypeError("Name must be a string.")

        name = " ".join(name.split())
        if not name:
            return self.__generate_name()

        errors = []

        if len(name) < MIN_NAME_LENGTH:
            errors.append(f"Name must be at least {MIN_NAME_LENGTH} characters long.")
        if len(name) > MAX_NAME_LENGTH:
            errors.append(f"Name must not exceed {MAX_NAME_LENGTH} characters.")
        if not all(char == " " or (char.isascii() and char.isalpha()) for char in name):
            errors.append("Name must contain only English letters and spaces.")

        if errors:
            raise ValueError("\n".join(errors))

        return name.title()

    def __str__(self) -> str:
        """Return the player's name as text."""
        return self.__name
