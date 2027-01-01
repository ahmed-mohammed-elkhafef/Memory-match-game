"""Save and load completed memory match results in JSON files."""

import json
import warnings
from pathlib import Path
from tempfile import TemporaryDirectory

from memory_match.config import DIFFICULTY_SETTINGS, RESULTS_FILE_PATH
from memory_match.core.game_result import GameResult


class StorageManager:
    """Manage result files independently of gameplay and ranking."""

    def __init__(self) -> None:
        """Use the configured results file for all storage operations."""
        self.__file_path: Path = RESULTS_FILE_PATH

    def save_result(self, result: GameResult) -> bool:
        """Append a valid result, preserving all existing list entries."""
        if not isinstance(result, GameResult):
            raise TypeError("Expected a GameResult object.")

        if (
            not isinstance(result.player_name, str)
            or not isinstance(result.difficulty, str)
            or result.difficulty not in DIFFICULTY_SETTINGS
            or type(result.attempts) is not int or result.attempts < 0
            or type(result.elapsed_time) is not int or result.elapsed_time < 0
            or type(result.score) is not int or result.score < 0
        ):
            warnings.warn("Cannot save a game result with invalid fields.")
            return False

        path = self.__file_path
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            try:
                content = path.read_bytes()
            except FileNotFoundError:
                content = b""

            # Keep raw records because load_results skips invalid entries and extra fields.
            try:
                # parse_constant only receives NaN, Infinity or -Infinity.
                # int rejects all three with ValueError.
                records = json.loads(content, parse_constant=int) if content else []
            except ValueError:
                records = None

            if not isinstance(records, list):
                number = 1
                while True:
                    backup = path.with_name(f"results_backup_{number}.json")
                    try:
                        with backup.open("xb") as file:
                            file.write(content)
                        break
                    except FileExistsError:
                        number += 1
                records = []

            records.append({
                "player_name": result.player_name,
                "difficulty": result.difficulty,
                "attempts": result.attempts,
                "elapsed_time": result.elapsed_time,
                "score": result.score,
            })
            # Complete the write on the same filesystem before replacing the original.
            with TemporaryDirectory(dir=path.parent) as directory:
                pending = Path(directory) / path.name
                pending.write_text(json.dumps(records), encoding="utf-8")
                pending.replace(path)
            return True
        except PermissionError:
            warnings.warn("Permission denied while saving results.")
            return False

    def load_results(self) -> list[GameResult]:
        """Read valid results, backing up malformed files and skipping bad records."""
        path = self.__file_path
        try:
            try:
                content = path.read_bytes()
            except FileNotFoundError:
                return []
            if not content:
                return []

            try:
                # parse_constant only receives NaN, Infinity or -Infinity.
                # int rejects all three with ValueError.
                records = json.loads(content, parse_constant=int)
            except ValueError:
                records = None

            if not isinstance(records, list):
                number = 1
                while True:
                    backup = path.with_name(f"results_backup_{number}.json")
                    try:
                        with backup.open("xb") as file:
                            file.write(content)
                        break
                    except FileExistsError:
                        number += 1
                path.write_text("[]", encoding="utf-8")
                return []
        except PermissionError:
            warnings.warn("Permission denied while loading results.")
            return []

        results = []
        for index, record in enumerate(records):
            if (
                not isinstance(record, dict)
                or not isinstance(record.get("player_name"), str)
                or not isinstance(record.get("difficulty"), str)
                or record["difficulty"] not in DIFFICULTY_SETTINGS
                or type(record.get("attempts")) is not int or record["attempts"] < 0
                or type(record.get("elapsed_time")) is not int or record["elapsed_time"] < 0
                or type(record.get("score")) is not int or record["score"] < 0
            ):
                warnings.warn(f"Skipping invalid result at index {index}.")
                continue

            results.append(GameResult(
                player_name=record["player_name"],
                difficulty=record["difficulty"],
                attempts=record["attempts"],
                elapsed_time=record["elapsed_time"],
                score=record["score"],
            ))
        return results