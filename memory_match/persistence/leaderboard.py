"""Rank completed games within each difficulty."""

from memory_match.core.game_result import GameResult
from memory_match.persistence.storage import StorageManager


class Leaderboard:
    """Assign competition ranks to results retrieved from storage."""

    def __init__(self, storage_manager: StorageManager) -> None:
        """Use the supplied storage manager for every ranking request."""
        self.__storage_manager = storage_manager

    def get_rankings(self, difficulty: str) -> list[tuple[int, GameResult]]:
        """Return all current ranks and original results for one difficulty."""
        results = self.__storage_manager.load_results()
        filtered = self.__filter_results(results, difficulty)
        ordered = self.__sort_results(filtered)
        return self.__assign_ranks(ordered)

    @staticmethod
    def __filter_results(
        results: list[GameResult], difficulty: str
    ) -> list[GameResult]:
        """Keep only results recorded at the requested difficulty."""
        return [result for result in results if result.difficulty == difficulty]

    @staticmethod
    def __sort_results(results: list[GameResult]) -> list[GameResult]:
        """Order by performance, then name, preserving recording order for ties."""
        return sorted(
            results,
            key=lambda result: (
                -result.score,
                result.elapsed_time,
                result.attempts,
                result.player_name.casefold(),
            ),
        )

    @staticmethod
    def __assign_ranks(results: list[GameResult]) -> list[tuple[int, GameResult]]:
        """Give tied performances the position of the first result in their group."""
        rankings: list[tuple[int, GameResult]] = []
        previous_performance = None
        rank = 0

        for position, result in enumerate(results, start=1):
            performance = (result.score, result.elapsed_time, result.attempts)
            if performance != previous_performance:
                rank = position
                previous_performance = performance
            rankings.append((rank, result))

        return rankings