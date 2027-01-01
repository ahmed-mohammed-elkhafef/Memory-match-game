"""Coordinate card selections, timing and results for one memory game."""

from typing import cast

from memory_match.core.board import Board
from memory_match.core.game_result import GameResult
from memory_match.core.game_statistics import GameStatistics
from memory_match.core.player import Player
from memory_match.core.scoring import calculate_score
from memory_match.enums import CardState, GameStatus, SelectionResult


class Game:
    """Manage a round for an existing player at the chosen difficulty."""

    def __init__(self, player: Player, difficulty: str) -> None:
        """Build the board and prepare the round without starting the timer."""
        self.__player: Player = player
        if isinstance(difficulty, str):
            difficulty = difficulty.strip().lower()
        self.__difficulty: str = difficulty
        self.__board: Board = Board(difficulty)
        self.__statistics: GameStatistics = GameStatistics(self.__board.total_pairs)
        self.__status: GameStatus = GameStatus.READY
        self.__first_card_id: int | None = None
        self.__second_card_id: int | None = None
        self.__result: GameResult | None = None

    @property
    def player(self) -> Player:
        """Return the current player."""
        return self.__player

    @property
    def difficulty(self) -> str:
        """Return the normalized difficulty."""
        return self.__difficulty

    @property
    def board(self) -> Board:
        """Return the current board."""
        return self.__board

    @property
    def statistics(self) -> GameStatistics:
        """Return the statistics for this round."""
        return self.__statistics

    @property
    def status(self) -> GameStatus:
        """Return the current phase of play."""
        return self.__status

    @property
    def first_card_id(self) -> int | None:
        """Return the first selected ID, if any."""
        return self.__first_card_id

    @property
    def second_card_id(self) -> int | None:
        """Return the second selected ID, if any."""
        return self.__second_card_id

    @property
    def score(self) -> int:
        """Calculate the score from the current attempts and elapsed seconds."""
        return calculate_score(
            self.difficulty, self.statistics.attempts, self.statistics.elapsed_time
        )

    def select_card(self, card_id: int | str) -> SelectionResult:
        """Check the ID and game state before revealing a card."""
        try:
            card = self.board.get_card_by_id(card_id)
        except (TypeError, ValueError):
            return SelectionResult.CARD_ID_NOT_FOUND

        if self.status is GameStatus.ENDED:
            return SelectionResult.SELECTION_AFTER_GAME_END
        if self.status is GameStatus.WAITING_TO_HIDE_CARDS:
            return SelectionResult.SELECTION_DURING_WAIT
        if card.card_id == self.__first_card_id:
            return SelectionResult.SAME_CARD_SELECTED
        if card.card_state is CardState.MATCHED:
            return SelectionResult.CARD_ALREADY_MATCHED

        if self.status is GameStatus.READY:
            self.statistics.start_timer()
            self.__status = GameStatus.PLAYING

        card.reveal()
        if self.__first_card_id is None:
            self.__first_card_id = card.card_id
            return SelectionResult.FIRST_CARD_SELECTED

        self.__second_card_id = card.card_id
        self.statistics.increment_attempts()
        first = self.board.get_card_by_id(self.__first_card_id)
        if first.matches(card):
            self.__handle_match()
            return SelectionResult.PAIR_MATCHED

        self.__status = GameStatus.WAITING_TO_HIDE_CARDS
        return SelectionResult.PAIR_MISMATCHED

    def resolve_mismatch(self) -> None:
        """Hide the pending pair when the caller finishes the delay."""
        if self.status is not GameStatus.WAITING_TO_HIDE_CARDS:
            raise RuntimeError("No mismatched pair is waiting to be hidden.")
        self.board.get_card_by_id(cast(int, self.__first_card_id)).hide()
        self.board.get_card_by_id(cast(int, self.__second_card_id)).hide()
        self.__clear_selection()
        self.__status = GameStatus.PLAYING

    def restart(self) -> None:
        """Start a fresh board for the same player and reset the statistics."""
        if self.status in (GameStatus.PLAYING, GameStatus.WAITING_TO_HIDE_CARDS):
            self.statistics.stop_timer()
        self.statistics.reset()
        self.__board = Board(self.difficulty)
        self.__clear_selection()
        self.__result = None
        self.__status = GameStatus.READY

    def get_result(self) -> GameResult:
        """Return the stored result only after the round has ended."""
        if self.__result is None:
            raise RuntimeError("The game has not ended.")
        return self.__result

    def __clear_selection(self) -> None:
        """Clear both IDs for the next attempt."""
        self.__first_card_id = None
        self.__second_card_id = None

    def __handle_match(self) -> None:
        """Keep the matched cards visible and finish on the last pair."""
        self.board.get_card_by_id(cast(int, self.__first_card_id)).mark_matched()
        self.board.get_card_by_id(cast(int, self.__second_card_id)).mark_matched()
        self.statistics.decrement_remaining_pairs()
        self.__clear_selection()
        if self.statistics.remaining_pairs == 0:
            self.__end_game()

    def __end_game(self) -> None:
        """Stop the timer and capture the final result once."""
        self.statistics.stop_timer()
        self.__status = GameStatus.ENDED
        self.__result = GameResult(
            player_name=self.player.name,
            difficulty=self.difficulty,
            attempts=self.statistics.attempts,
            elapsed_time=self.statistics.elapsed_time,
            score=self.score,
        )