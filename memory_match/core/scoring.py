"""Calculate the current score for a memory game."""

from memory_match.config import (
    ATTEMPT_PENALTIES,
    DIFFICULTY_SETTINGS,
    TIME_PENALTIES,
)


def calculate_score(difficulty: str, attempts: int, elapsed_time: int) -> int:
    """Return the score after penalties for elapsed seconds and extra attempts.

    Only the highest threshold reached in each table applies. Both
    deductions use the initial score, and only the final score is truncated.
    """
    settings = DIFFICULTY_SETTINGS[difficulty]
    initial_score = settings["initial_score"]
    total_pairs = (settings["rows"] * settings["columns"]) // 2
    extra_attempts = max(0, attempts - total_pairs)

    time_penalty = 0
    for threshold in sorted(TIME_PENALTIES, reverse=True):
        if elapsed_time >= threshold:
            time_penalty = TIME_PENALTIES[threshold]
            break

    attempt_penalty = 0
    for threshold in sorted(ATTEMPT_PENALTIES, reverse=True):
        if extra_attempts >= threshold:
            attempt_penalty = ATTEMPT_PENALTIES[threshold]
            break

    time_deduction = initial_score * time_penalty / 100
    attempt_deduction = initial_score * attempt_penalty / 100
    score = initial_score - time_deduction - attempt_deduction
    return int(max(0, score))