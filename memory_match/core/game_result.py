"""Represent the final result of a completed memory match game."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GameResult:
    """Store the player name, difficulty and final statistics for one completed game."""

    player_name: str
    difficulty: str
    attempts: int
    elapsed_time: int
    score: int