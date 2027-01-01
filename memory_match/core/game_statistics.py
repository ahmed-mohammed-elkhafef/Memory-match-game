"""Track attempts, pairs and elapsed time for a memory game."""

import time


class GameStatistics:
    """Track statistics for a single round."""

    def __init__(self, total_pairs: int) -> None:
        """Initialize the counters and timer for the given number of pairs."""
        self.__total_pairs: int = total_pairs
        self.__remaining_pairs: int
        self.__attempts: int
        self.__start_time: float | None = None
        self.__end_time: float | None = None
        self.reset()

    @property
    def total_pairs(self) -> int:
        """Return the total number of pairs."""
        return self.__total_pairs

    @property
    def remaining_pairs(self) -> int:
        """Return the number of pairs still to match."""
        return self.__remaining_pairs

    @property
    def attempts(self) -> int:
        """Return the number of attempts."""
        return self.__attempts

    @property
    def matched_pairs(self) -> int:
        """Calculate the number of pairs already matched."""
        return self.__total_pairs - self.__remaining_pairs

    @property
    def elapsed_time(self) -> int:
        """Return whole seconds elapsed since the timer started."""
        if self.__start_time is None:
            return 0
        if self.__end_time is None:
            return int(time.monotonic() - self.__start_time)
        return int(self.__end_time - self.__start_time)

    def start_timer(self) -> None:
        """Start the timer once per round."""
        if self.__end_time is not None:
            raise RuntimeError("Reset the statistics before restarting the timer.")
        if self.__start_time is not None:
            raise RuntimeError("The timer is already running.")
        self.__start_time = time.monotonic()

    def stop_timer(self) -> None:
        """Record the end time of a running timer."""
        if self.__start_time is None:
            raise RuntimeError("The timer has not started.")
        if self.__end_time is not None:
            raise RuntimeError("The timer has already stopped.")
        self.__end_time = time.monotonic()

    def increment_attempts(self) -> None:
        """Count one attempt while pairs remain."""
        if self.__remaining_pairs == 0:
            raise RuntimeError("Cannot count attempts after all pairs are matched.")
        self.__attempts += 1

    def decrement_remaining_pairs(self) -> None:
        """Remove one pair from the remaining count."""
        if self.__remaining_pairs == 0:
            raise RuntimeError("No pairs remain.")
        self.__remaining_pairs -= 1

    def reset(self) -> None:
        """Restore the initial statistics unless the timer is running."""
        if self.__start_time is not None and self.__end_time is None:
            raise RuntimeError("Stop the timer before resetting the statistics.")
        self.__remaining_pairs = self.__total_pairs
        self.__attempts = 0
        self.__start_time = None
        self.__end_time = None