"""Test the public behavior of Player."""

import pytest

from memory_match.core.player import Player


@pytest.mark.parametrize(
    "name, expected",
    [
        pytest.param("Gamal", "Gamal", id="valid-name"),
        pytest.param("  Gamal  ", "Gamal", id="outer-spaces"),
        pytest.param("Gamal      Mohamed", "Gamal Mohamed", id="repeated-spaces"),
        pytest.param("gAmAl mOHamed", "Gamal Mohamed", id="title-case"),
        pytest.param("\tGamal\t", "Gamal", id="outer-tabs"),
        pytest.param("Gamal\tMohamed", "Gamal Mohamed", id="internal-tab"),
        pytest.param("Gamal\nMohamed", "Gamal Mohamed", id="internal-newline"),
        pytest.param(" Gamal \t\n Mohamed ", "Gamal Mohamed", id="mixed-whitespace"),
        pytest.param("Ali", "Ali", id="length-3"),
        pytest.param("Omar", "Omar", id="length-4"),
        pytest.param("abcdefghijklmn", "Abcdefghijklmn", id="length-14"),
        pytest.param("abcdefghijklmno", "Abcdefghijklmno", id="length-15"),
    ],
)
def test_valid_name(name: str, expected: str) -> None:
    """Store the normalized name."""
    assert Player(name).name == expected


def test_read_only_name() -> None:
    """Reject changes to the name property."""
    player = Player("Gamal")
    with pytest.raises(AttributeError, match="name"):
        player.name = "Ali"
    assert player.name == "Gamal"


def test_string_representation() -> None:
    """Use the normalized name as the string representation."""
    assert str(Player("gAmAl")) == "Gamal"


def test_automatic_names() -> None:
    """Check the sequence without assuming a starting counter value."""
    first_name = Player().name
    number = int(first_name.split()[-1])
    assert first_name == f"Anonymous {number}"
    assert Player("Gamal").name == "Gamal"
    assert Player(None).name == f"Anonymous {number + 1}"
    assert Player("").name == f"Anonymous {number + 2}"
    assert Player("   ").name == f"Anonymous {number + 3}"
    assert Player(" \t\n ").name == f"Anonymous {number + 4}"


@pytest.mark.parametrize(
    "name, message",
    [
        pytest.param("Al", r"^Name must be at least 3 characters long\.$", id="length-2"),
        pytest.param("  Al  ", r"^Name must be at least 3 characters long\.$", id="after-trim"),
        pytest.param("abcdefghijklmnop", r"^Name must not exceed 15 characters\.$", id="length-16"),
    ],
)
def test_invalid_length(name: str, message: str) -> None:
    """Check length after removing extra spaces."""
    with pytest.raises(ValueError, match=message):
        Player(name)


@pytest.mark.parametrize(
    "name",
    [
        pytest.param("جمال", id="arabic"),
        pytest.param("12345", id="digits"),
        pytest.param("Gamal123", id="letters-and-digits"),
        pytest.param("Gamal@#", id="symbols"),
        pytest.param("Gamal_Ali", id="underscore"),
        pytest.param("Gamal-Ali", id="hyphen"),
    ],
)
def test_invalid_characters(name: str) -> None:
    """Reject characters other than English letters and spaces."""
    with pytest.raises(ValueError, match=r"^Name must contain only English letters and spaces\.$"):
        Player(name)


@pytest.mark.parametrize(
    "name",
    [
        pytest.param(123, id="integer"),
        pytest.param(False, id="boolean"),
        pytest.param([], id="list"),
    ],
)
def test_invalid_type(name: object) -> None:
    """Reject non-string values other than None."""
    with pytest.raises(TypeError, match=r"^Name must be a string\.$"):
        Player(name)


def test_multiple_errors() -> None:
    """Report both length and character errors in one exception."""
    message = (
        r"^Name must be at least 3 characters long\.\n"
        r"Name must contain only English letters and spaces\.$"
    )
    with pytest.raises(ValueError, match=message):
        Player("@1")