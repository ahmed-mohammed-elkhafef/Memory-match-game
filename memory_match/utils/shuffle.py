"""Shuffle lists without changing the original list."""

import random
from typing import TypeVar


def get_shuffled_list(items: list) -> list:
    """Return a randomly shuffled shallow copy of items.

    Raise TypeError if items is not a list and ValueError if it contains
    fewer than two elements.
    """
    if not isinstance(items, list):
        raise TypeError("items must be a list.")
    if len(items) < 2:
        raise ValueError("items must contain at least two elements.")

    shuffled_items = items.copy()
    random.shuffle(shuffled_items)
    return shuffled_items