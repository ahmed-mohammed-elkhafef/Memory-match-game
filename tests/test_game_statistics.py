"""Test game statistics through the public interface."""

from unittest.mock import Mock, patch

import pytest

from memory_match.core.game_statistics import GameStatistics


@pytest.mark.parametrize("total_pairs", [6, 8, 12])
def test_initial_statistics(total_pairs: int) -> None:
    """Verify the initial values for each board size."""
    stats = GameStatistics(total_pairs)
    assert stats.total_pairs == stats.remaining_pairs == total_pairs
    assert stats.matched_pairs == stats.attempts == stats.elapsed_time == 0


@pytest.mark.parametrize(
    "name", ["total_pairs", "remaining_pairs", "matched_pairs", "attempts", "elapsed_time"]
)
def test_read_only_properties(name: str) -> None:
    """Reject direct assignment to public properties."""
    stats = GameStatistics(6)
    with pytest.raises(AttributeError):
        setattr(stats, name, 1)


def test_increment_attempts() -> None:
    """Count each attempt independently of the timer."""
    stats = GameStatistics(6)
    for expected in range(1, 4):
        stats.increment_attempts()
        assert stats.attempts == expected
        assert stats.remaining_pairs == 6


def test_pair_counts() -> None:
    """Update both pair counts after each match and prevent underflow."""
    stats = GameStatistics(6)
    for matched in range(1, 7):
        stats.decrement_remaining_pairs()
        assert stats.remaining_pairs == 6 - matched
        assert stats.matched_pairs == matched
    with pytest.raises(RuntimeError):
        stats.decrement_remaining_pairs()
    assert stats.remaining_pairs == 0


@patch("memory_match.core.game_statistics.time.monotonic")
def test_last_match_blocks_attempts_before_timer_stops(clock: Mock) -> None:
    """Block new attempts immediately while the timer continues running."""
    stats = GameStatistics(6)
    clock.return_value = 10.0
    stats.start_timer()
    for _ in range(6):
        stats.increment_attempts()
        stats.decrement_remaining_pairs()
    clock.return_value = 12.0
    with pytest.raises(RuntimeError):
        stats.increment_attempts()
    assert stats.attempts == 6
    assert stats.elapsed_time == 2
    stats.stop_timer()


@patch("memory_match.core.game_statistics.time.monotonic")
def test_elapsed_time(clock: Mock) -> None:
    """Truncate elapsed seconds and freeze the result when stopped."""
    stats = GameStatistics(6)
    clock.return_value = 10.75
    assert stats.elapsed_time == 0
    assert type(stats.elapsed_time) is int
    stats.start_timer()
    clock.return_value = 11.5
    assert stats.elapsed_time == 0
    clock.return_value = 14.5
    assert stats.elapsed_time == 3
    assert type(stats.elapsed_time) is int
    clock.return_value = 16.5
    stats.stop_timer()
    assert stats.elapsed_time == 5
    assert type(stats.elapsed_time) is int
    clock.return_value = 100.0
    assert stats.elapsed_time == 5


def test_stop_before_start() -> None:
    """Reject stopping a timer that has never started."""
    stats = GameStatistics(6)
    with pytest.raises(RuntimeError):
        stats.stop_timer()


@pytest.mark.parametrize("operation", ["start_timer", "reset"])
@patch("memory_match.core.game_statistics.time.monotonic", return_value=0.0)
def test_invalid_operations_while_running(clock: Mock, operation: str) -> None:
    """Reject a second start or a reset while timing."""
    stats = GameStatistics(6)
    stats.start_timer()
    with pytest.raises(RuntimeError):
        getattr(stats, operation)()
    clock.return_value = 2.0
    assert stats.elapsed_time == 2


@pytest.mark.parametrize("operation", ["start_timer", "stop_timer"])
@patch("memory_match.core.game_statistics.time.monotonic")
def test_invalid_operations_after_stop(clock: Mock, operation: str) -> None:
    """Reject starting or stopping a stopped timer before reset."""
    clock.side_effect = [10.0, 15.0]
    stats = GameStatistics(6)
    stats.start_timer()
    stats.stop_timer()
    with pytest.raises(RuntimeError):
        getattr(stats, operation)()


@patch("memory_match.core.game_statistics.time.monotonic")
def test_reset_and_restart(clock: Mock) -> None:
    """Restore all initial values and allow a fresh timer to start."""
    clock.side_effect = [10.0, 15.0, 30.0, 32.0]
    stats = GameStatistics(8)
    stats.start_timer()
    stats.increment_attempts()
    stats.decrement_remaining_pairs()
    stats.stop_timer()
    stats.reset()
    assert stats.total_pairs == stats.remaining_pairs == 8
    assert stats.matched_pairs == stats.attempts == stats.elapsed_time == 0
    stats.start_timer()
    assert stats.elapsed_time == 2