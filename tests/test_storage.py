"""Test JSON storage using only temporary results files."""

import json
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

from memory_match.core.game_result import GameResult
from memory_match.persistence import storage
from memory_match.persistence.storage import StorageManager


FIRST = GameResult("Gamal", "easy", 8, 45, 1000)
SECOND = GameResult("Ahmed", "medium", 12, 75, 1425)
RECORD = {
    "player_name": "Gamal",
    "difficulty": "easy",
    "attempts": 8,
    "elapsed_time": 45,
    "score": 1000,
}


@pytest.fixture(autouse=True)
def path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Redirect every manager to a fresh temporary path before construction."""
    target = tmp_path / "data" / "results.json"
    monkeypatch.setattr(storage, "RESULTS_FILE_PATH", target)
    return target


@pytest.fixture
def existing(path: Path) -> Path:
    """Create a temporary file with one valid record."""
    path.parent.mkdir()
    path.write_text(json.dumps([RECORD]), encoding="utf-8")
    return path


def test_load_missing_file(path: Path) -> None:
    """Reading a missing file must not create it."""
    assert StorageManager().load_results() == []
    assert not path.exists()


def test_load_empty_file(existing: Path) -> None:
    """Keep an empty file unchanged."""
    existing.write_bytes(b"")
    assert StorageManager().load_results() == []
    assert existing.read_bytes() == b""


def test_first_save_creates_directory_and_json(path: Path) -> None:
    """Write exactly the five result fields in a JSON list."""
    assert not path.parent.exists()
    assert StorageManager().save_result(FIRST) is True
    assert json.loads(path.read_text(encoding="utf-8")) == [RECORD]


def test_reopen_after_multiple_saves(path: Path) -> None:
    """Keep previous rounds and allow identical results."""
    manager = StorageManager()
    for result in (FIRST, SECOND, FIRST):
        assert manager.save_result(result) is True
    results = StorageManager().load_results()
    assert results == [FIRST, SECOND, FIRST]
    assert all(isinstance(item, GameResult) for item in results)


@pytest.mark.parametrize("operation", ["load", "save"])
@pytest.mark.parametrize("content", [
    pytest.param(b'{"broken":', id="malformed-json"),
    pytest.param(b"[NaN]", id="nan"),
    pytest.param(b"[Infinity]", id="positive-infinity"),
    pytest.param(b"[-Infinity]", id="negative-infinity"),
    pytest.param(
        b"[" + b"9" * (sys.get_int_max_str_digits() + 1) + b"]",
        id="oversized-integer",
        marks=pytest.mark.skipif(
            sys.get_int_max_str_digits() == 0, reason="Python integer limit disabled"
        ),
    ),
    pytest.param(b'{"score": 10}', id="object"),
    pytest.param(b'null', id="null"),
    pytest.param(b'42', id="number"),
])
def test_backup_before_recovery(existing: Path, content: bytes, operation: str) -> None:
    """Preserve each corrupt file and never overwrite an earlier backup."""
    manager = StorageManager()
    for number in (1, 2):
        existing.write_bytes(content + b" " * number)
        if operation == "load":
            assert manager.load_results() == []
            expected = []
        else:
            assert manager.save_result(FIRST) is True
            expected = [RECORD]
        assert json.loads(existing.read_text(encoding="utf-8")) == expected
    for number in (1, 2):
        backup = existing.with_name(f"results_backup_{number}.json")
        assert backup.read_bytes() == content + b" " * number


@pytest.mark.parametrize("field", list(RECORD))
def test_skip_missing_field(existing: Path, field: str) -> None:
    """Skip only the incomplete record and leave the file intact."""
    incomplete = RECORD.copy()
    del incomplete[field]
    content = json.dumps([RECORD, incomplete, RECORD])
    existing.write_text(content, encoding="utf-8")
    with pytest.warns(UserWarning, match="index 1"):
        assert StorageManager().load_results() == [FIRST, FIRST]
    assert existing.read_text(encoding="utf-8") == content


@pytest.mark.parametrize("field,value", [
    pytest.param("player_name", 123, id="numeric-name"),
    pytest.param("difficulty", [], id="difficulty-list"),
    pytest.param("difficulty", "unknown", id="unknown-difficulty"),
    pytest.param("attempts", "8", id="text-attempts"),
    pytest.param("elapsed_time", 1.5, id="fractional-time"),
    pytest.param("score", None, id="null-score"),
    pytest.param("attempts", True, id="boolean-attempts"),
    pytest.param("attempts", -1, id="negative-attempts"),
    pytest.param("elapsed_time", -1, id="negative-time"),
    pytest.param("score", -1, id="negative-score"),
])
@pytest.mark.parametrize("operation", ["load", "save"])
def test_invalid_fields(existing: Path, field: str, value: object, operation: str) -> None:
    """Apply the same validation on both paths without changing stored data."""
    manager = StorageManager()
    invalid = RECORD.copy()
    invalid[field] = value
    if operation == "load":
        existing.write_text(json.dumps([invalid, RECORD]), encoding="utf-8")
    original = existing.read_bytes()
    with pytest.warns(UserWarning):
        if operation == "load":
            assert manager.load_results() == [FIRST]
        else:
            result = GameResult(
                invalid["player_name"], invalid["difficulty"], invalid["attempts"],
                invalid["elapsed_time"], invalid["score"],
            )
            assert manager.save_result(result) is False
    assert existing.read_bytes() == original


def test_preserve_invalid_records_and_extra_fields(existing: Path) -> None:
    """Filter on load only and preserve the original entries on save."""
    records = [None, {"score": -1}, dict(RECORD, date="yesterday")]
    existing.write_text(json.dumps(records), encoding="utf-8")
    manager = StorageManager()
    with pytest.warns(UserWarning) as caught:
        assert manager.load_results() == [FIRST]
    assert len(caught) == 2
    assert manager.save_result(FIRST) is True
    assert json.loads(existing.read_text(encoding="utf-8")) == records + [RECORD]


def test_accept_zero_values() -> None:
    """Allow zero without applying gameplay rules."""
    result = GameResult("A", "hard", 0, 0, 0)
    manager = StorageManager()
    assert manager.save_result(result) is True
    assert manager.load_results() == [result]


@pytest.mark.parametrize("argument", [
    pytest.param(RECORD, id="dictionary"),
    pytest.param(None, id="none"),
])
def test_reject_non_result(argument: object, path: Path) -> None:
    """Reject other argument types before writing."""
    with pytest.raises(TypeError, match="GameResult"):
        StorageManager().save_result(argument)
    assert not path.exists()


@pytest.mark.parametrize("operation,blocked", [
    pytest.param("load", "read_bytes", id="load-read-denied"),
    pytest.param("save", "read_bytes", id="save-read-denied"),
    pytest.param("save", "write_text", id="save-write-denied"),
    pytest.param("save", "replace", id="replace-denied"),
])
def test_permission_errors(
    existing: Path, monkeypatch: pytest.MonkeyPatch, operation: str, blocked: str
) -> None:
    """Simulate denied access and verify the original results survive."""
    original = existing.read_bytes()
    manager = StorageManager()
    with monkeypatch.context() as patch:
        patch.setattr(Path, blocked, Mock(side_effect=PermissionError))
        with pytest.warns(UserWarning, match="Permission denied"):
            if operation == "load":
                assert manager.load_results() == []
            else:
                assert manager.save_result(SECOND) is False
    assert existing.read_bytes() == original


def test_partial_write_preserves_results(existing: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A failure after writing starts must leave the old file intact."""
    original = existing.read_bytes()

    def interrupt_write(path: Path, data: str, encoding: str) -> int:
        """Write only the first few characters before losing access."""
        with path.open("w", encoding=encoding) as file:
            file.write(data[:7])
            raise PermissionError

    monkeypatch.setattr(Path, "write_text", interrupt_write)
    with pytest.warns(UserWarning, match="Permission denied"):
        assert StorageManager().save_result(SECOND) is False
    assert existing.read_bytes() == original
    assert list(existing.parent.iterdir()) == [existing]