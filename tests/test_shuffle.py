"""Test list shuffling, input validation, and reproducibility."""

import random
from collections import Counter

import pytest

from memory_match.utils.shuffle import get_shuffled_list


@pytest.mark.parametrize("items", [[1, 2], [1, 2, 3, 4], ["a", "a", "b", "b"]])
def test_shuffle_preserves_contents(items):
    """Return a separate list with the same elements and frequencies."""
    original = items.copy()
    result = get_shuffled_list(items)

    assert isinstance(result, list)
    assert result is not items
    assert items == original
    assert len(result) == len(original)
    assert Counter(result) == Counter(original)


def test_shuffle_preserves_references():
    """Keep the original objects, including repeated references."""
    first = []
    second = []
    result = get_shuffled_list([first, second, first])

    assert sum(item is first for item in result) == 2
    assert sum(item is second for item in result) == 1


@pytest.mark.parametrize("items", [[], [1]])
def test_shuffle_rejects_short_lists(items):
    """Require at least two elements."""
    with pytest.raises(ValueError, match="at least two elements"):
        get_shuffled_list(items)


@pytest.mark.parametrize("items", [None, 42, "abc", (1, 2), {1, 2}, {}])
def test_shuffle_rejects_non_lists(items):
    """Reject inputs that are not lists."""
    with pytest.raises(TypeError, match="must be a list"):
        get_shuffled_list(items)


@pytest.mark.parametrize(
    "seed, expected",
    [
        (42, [4, 2, 3, 5, 1, 6]),
        (10, [3, 6, 2, 4, 1, 5]),
        (7, [5, 1, 6, 4, 2, 3]),
    ],
)
def test_shuffle_with_fixed_seed(seed, expected):
    """Check the expected order and reproduce it with the same seed."""
    items = [1, 2, 3, 4, 5, 6]
    previous_state = random.getstate()
    try:
        random.seed(seed)
        first_result = get_shuffled_list(items)
        random.seed(seed)
        second_result = get_shuffled_list(items)
    finally:
        random.setstate(previous_state)

    assert first_result == expected
    assert second_result == first_result